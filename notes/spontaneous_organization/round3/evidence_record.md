# Round 3 evidence record

*Snapshot: 2027-01-01; baseline `16082b14` plus Round-3 work and post-audit
corrections on the current worktree. Governing vision: `DIRECTION.md`;
operator acceptance recorded in
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`.*

## Verified artifacts (snapshot plus current auditor-corrected lane reruns)

- A5: 11 tests passed; verify 629/0.
- A6: 15 tests passed; `verify.py` PASS 24 check groups; current regenerated
  data sha `8bfafeca…` (note sha `c258025b…`; README sha `9c330e01…`;
  superseding `e55a6e2b…`/`635c7b2c…`). Corrected statements:
  full-occupancy `Z^d` has `P^V(tau=inf)=1` for every `lambda>=0`; fixed-site
  infection probability tends to 0 for `lambda<=lambda_c`, while for
  `lambda>lambda_c` the full-occupancy law converges to a nontrivial stationary
  distribution with positive fixed-site density (not necessarily full
  occupancy). The `K_n` caution is preserved: finite-`n` statements only, no
  locally finite infinite `K_n` limit, and the mean-field ODE/density is a
  moment closure, not a probability measure. Star initial-law correction: hub
  seed `(1,0)` has first-event extinction `1/(N+1)` at unit rates
  (`1/(1+lambda*N)` general) vs leaf seed `(0,1)` `1/2` (`1/(1+lambda)`
  general), independent of `N`; conditional on hub survival over any fixed
  positive interval `[0,t]`, `L_t ~ Bin(N,p_t)` with
  `p_t=(beta/(beta+delta))(1-e^{-(beta+delta)t})>0`, so a macroscopic leaf
  fraction forms w.h.p.; the earlier claim that macroscopic initialization is
  necessary for hub-seed high-probability exponential survival is withdrawn.
  For a leaf seed the fixed positive early-extinction probability
  `1/(1+lambda)` precludes unconditional `P_n(tau>e^{bn})->1` (Jo's Theorem 2.1
  is stated for macroscopic leaf occupancy). Preserved: `1/lambda` mean factor,
  `alpha=beta=0,delta=1,lambda=1/2` limit `2(1-2^{-n})->2`, single-seed
  `lambda_c(Z)` a.s. extinction, exact star bound
  `9502720/27544209<25/68<e^{-1}`.
- A7: 11 tests passed; verify_qsd 3557/0.
- B6: 16 tests passed; `verify_b6.py` 326/326 checks, 32/32 tamper probes;
  results sha `bf0cd873…`; verification sha `b3315da2…` (superseding
  `4e8c55be…`/`b51523c0…`). Corrections verified:
  observer worlds require active link registers and live enablers for
  propagation and live endpoints for installation; direct all-live
  `(1,1,1,1)` is unreachable (`maintenance_writes_per_cycle_all_live=null`;
  max reachable live support 3 bits, computed interleaved reset cycle 3 writes)
  while relay all-live `(1,1,1,1,1)` is reachable (5 live bits, computed
  interleaved cycle 5 writes); full-reset `n+e` identity assumes interleaved
  resets and is **exact restoration**; predicate recovery has lower bound
  `n+(n-1)=2n-1` (five-site cycle exact Dijkstra 10 exact vs 9 predicate, 5
  signal propagations + 4 register reinstalls; spanning tree 9 vs 9);
  simultaneous reset is absorbing; capacity direction shows extra
  registers lower tolerable decay (`p=1/16`: `D(14)>0` at `M=15`, `D(19)<0`
  at `M=20`); complete5 two reachable five-register goal states both
  constructed in 9 events require 0 vs 1 repair after breaking edge (3,4)
  (non-bridge vs bridge); effective propagation distance is measured from the
  current live source set `L(s)`: `D_prop(s,v)=min_{u in L(s)} d_H(u,v)`,
  `D_cons<=D_prop<=d_H(u0,v)`; source-specific equality requires `u0` to be a
  nearest live source (e.g. `L(s)={u0}`), and executable equality additionally
  requires no install shortcut (sufficient: frozen registers/prop-only);
  reachable damaged complete5 `P_5` examples: unique live source `{0}` graph
  4 / prop-only 4 / constructive 2 via `install:3,prop:3:4`; live sites
  `{0,3}` graph `d_H(0,4)=4` / prop-only and constructive 1 via `prop:9:4`;
  frozen registers alone are insufficient; diameter-frontier and Hamiltonian
  diameters are frozen-register
  realized-subgraph diameters; executable propagation distance by 0-1 BFS over
  link-install/propagation events (direct 1, relay 2; dead supplied link
  potential hop 2->1, executable remains 2); hardcoded 4-vs-5 all-live claim
  removed from README.
- C6: 8 unit OK; verify_c6 275/0.
- C7: 10 tests passed; verify_c7 16/16; commitment bundle sha `ce2c703f…d82343`.
- D6: 13 tests passed; study check PASS `8f29e0b6…6deb17`; verify 26/26;
  MD/SED separation requires damaged value 2; raw-reset shared-event
  single-input-guard MGR gives SED=MD 90/90; AND-guard seeding fails 9/64,
  1080/4096.
- D7: partial; 13 tests passed; study rc0; no verifier/data/README.
- E3 (Round-2, current corrected): 13 tests passed; `check_e3.py` 427/0;
  data sha `bad63d30…`; E3_README sha `411441f3…`; manifest sha `9896f67d…`;
  manifest hashes match. Verified: feasibility, combined-cost diamonds
  (`c(a)+c(b)<=r`), endpoints, remaining budget and causal classes preserved
  on feasible slice; only `P_UH`/`P_UC` equal conditioned unrestricted laws;
  for feasible word `w` the sequential/conditioned weight ratio is
  `rho(w) Z_R` with `rho(w)=prod_t |E|/|A|`, so equality holds iff `rho` is
  constant on the feasible slice (affordable-set change necessary but not
  sufficient); exact counterexample four independent one-shot events costs
  `1,1,2,2`, budget 3, horizon 2 gives budgeted `P_UE=P_US=1/6` vs
  conditioned unrestricted `1/5` (`P_UH=P_UC=1/5`, nonconstant `rho` 1 vs
  3/2); Counterexample 1/2 vs 1/2 (roots `a,b`, continuations `c,d` both
  enabled after either root, costs `1,1,1,2`, budget 2, horizon 2) removes
  `d` from every branch but has constant `rho=2`, `Z_R=1/2`, so both laws
  assign `1/2` to `ac,bc` (`TV=0`). Selection-information proof corrected to
  `2^{-c} <= p <= N_G 2^{-c}`, equivalently `1 <= p*b_min <= N_G`
  (`b_min=2^c`); path growth L6 `1/64 <= 7/32 <= 35/64`; cycle growth L6
  `1/512 <= 11/32 <= 53/128`.
- E6: 11 tests passed; check_e6 302/0. E7: 10 tests; verify_e7 143/0.
- F5: 11 tests passed; check_f5 56/0. F6: 10 tests; check_f6 275/0, 6 tamper.
- F7: 9 tests; verify 13/13.
- H3: 19 tests; verify_rcr 609/18 worlds. H4: 13 tests; verify_tsf 648.
- Round-2 completed repairs: B1 12 tests; b1_verify 693/0 checks, 12/12
  tamper probes; results sha `0031c65d…`; verification sha `0bead197…`;
  allowed-vs-active link boundary: rootless fixed allowed-link minimum 4
  (three labeled C4 + K4), rootless active minimum 3; active-link cap 3
  `F_K4_common_cap3` reaches `O_common` at cost 16 identically to `A_cap3`
  (16/34/43/17), while `F_C4_cap3`, `F_K4_strict_cap3` and cap<=2 fail; CE2
  corrected: `F_star0::star3` 295.0425 vs `A::star3` 2307.2046 expected events
  under high_nucleation, only accessibility/repair tie; B4 corrected to 15
  tests; `b4_verify.py` 1715/0 checks; explicit
  `first_distinction_available`/`HistoryPhase` replay and BFS
  (`initial_empty_history` vs `post_first_event`; supplied-state resumes never
  restore seed permission; auditor word `seed_0,form_01,decay_node_0,seed_1,
  conduct_1_to_0,renew_01` rejected at zero-indexed step 3 `seed_1` on all
  topologies); current worktree results sha `325e6fd2…` (committed correction
  baseline `1ae988a5…`); conduct-only accessibility and full six-kind alphabet
  preserved. G4 10 tests; verify 200/0; G2 code 13 tests and verify 343/0
  (note absent); A3 incomplete (py_compile only).
- G6 code only (`g6_run_all.py` rc0, data sha `b60515b7…a581a` identical);
  no README/note/test/verifier.
- Lean: `Round2Central.lean` sha `780e1b78…b968`,
  `LaneCExtinction.lean` sha `9f8e35c6…d66929`,
  `Round3Lean.lean` sha `e038e79a…` all compile rc0 with standard axioms
  only. Round3Lean fixes the narrower E3 feasibility/endpoint/cost/
  remaining-budget quotient core (`additive_resource_quotient_sound`,
  `diamond_additive_resource`), not selection-law restriction; its one-shot
  `bitStep` matches `TwoSiteBitWorld` in `e3_core.py` (`aa`/`bb` disabled,
  nonadditive `r>=1`), and the Python witness `ab`,`ba` is legal in all
  variants (no-resource, additive, nonadditive).
- Verification total snapshot: 213 tests passed (2027-01-01 12:12 snapshot);
  current corrected lane reruns A6 15, B4 15, B6 16, B1 12 passed, with E3's
  13 Round-2 tests separate; no unified re-snapshotted total is asserted. The
  preserved `VERIFICATION_ROUND3.md` file is a 2027-01-01 report (in-file
  snapshots through 14:41 UTC) and was not edited in this docs-sync step; its
  A6/B4/B6/E3 counts and hashes are superseded by the current reruns above.
  Incomplete lanes remain A3 (py_compile only), D7 partial, G6 code/results
  only, G2 note absent, and absent lanes C5/B5/B7/D5/E5/G5/F4/E1.

## Read-only/prior context

All work is additive under `experiments/spontaneous_organization/round3/`,
`notes/spontaneous_organization/round3/`, and newly completed Round-2 lane
files. Historical branches and Round-1/Round-2 artifacts are preserved. No
physical, quantum, gravitational, metric, dimension or agency claim is made.
No unified verification gate total beyond the snapshot plus current lane reruns
is asserted.

## Evidence boundaries

The adversarial review (`ADVERSARIAL_REVIEW_ROUND3.md`) establishes that
Round 3 provides boundary/calibration and definitional advances, not a positive
demonstration of rootless autonomous cumulative organization without supplied
seed/potential connectivity. All numerical brackets/eigenvalue claims must be
read with the exact-vs-numeric caveats recorded in the lane notes and review.
D6's MD/SED separation relies on the declared damaged value 2; raw-reset
shared-event single-input-guard MGR collapses to SED=MD. B4 graph hop metrics
are not executable conduct costs; operational accessibility uses executable
conduct events and full-alphabet controls, and first-distinction permission is
part of the history phase, not physical state equality. B6 geometry-idle is
claimed only for the specific quantities named (exact-restoration full-reset
count, predicate-recovery minimum `2n-1`, signal-kill repair, canonical-tree
values, stochastic chain through `M`), not for writable register-break repair;
simultaneous all-live reset is absorbing; capacity statements concern non-full
states only; effective propagation distance is measured from the current live
source set `L(s)` as `D_prop(s,v)=min_{u in L(s)} d_H(u,v)`; source-specific
equality requires a nearest live source and executable equality additionally
requires no install shortcut (frozen registers alone are insufficient). B1
distinguishes allowed from active links (rootless fixed allowed minimum 4,
rootless active minimum 3; `F_K4_common_cap3` reaches `O_common` at 16
identically to `A_cap3`; CE2 only accessibility/repair tie). A6 star hub-seed
survival does not require macroscopic initialization (conditional binomial
leaf formation); only the leaf seed has fixed positive early-extinction
probability `1/(1+lambda)`. E3 additive preservation covers
feasibility/diamonds/endpoints/remaining budget/causal classes, not
`P_UE`/`P_US` restriction; `P_UE`/`P_US` equal conditioned unrestricted laws
iff `rho=prod_t |E|/|A|` is constant on the feasible slice; its
selection-information proof inequality is `2^{-c} <= p <= N_G 2^{-c}`
equivalently `1 <= p*b_min <= N_G`.
