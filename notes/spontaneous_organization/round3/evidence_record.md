# Round 3 evidence record

*Snapshot: 2027-01-01, latest verification snapshot 18:03 UTC; HEAD `dd130b23`
plus 13 uncommitted Round-2/3 lane corrections on the current worktree.
Governing vision: `DIRECTION.md`; operator acceptance recorded in
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`.*

## Verified artifacts (snapshot plus current auditor-corrected lane reruns)

- A5: 11 tests passed; verify 629/0.
- A6: 15 tests passed; `verify.py` PASS 24 check groups; current regenerated
  data sha `8bfafeca…` (note sha `d14c7dc6…`; README sha `71ce6e3c…`;
  superseding `c258025b…`/`9c330e01…`). Corrected statements:
  full-occupancy `Z^d` has `P^V(tau=inf)=1` for every `lambda>=0`; fixed-site
  infection probability tends to 0 for `lambda<=lambda_c(Z^d)`, while for
  `lambda>lambda_c(Z^d)` the full-occupancy law converges to a nontrivial
  stationary distribution with positive fixed-site density (not necessarily
  full occupancy); general lattice statements use dimension-indexed
  `lambda_c(Z^d)` for all `d>=1`, with `lambda_c(Z)` explicitly the `d=1`
  path/ring specialization. The `K_n` caution is preserved: finite-`n`
  statements only, no locally finite infinite `K_n` limit, and the mean-field
  ODE/density is a moment closure, not a probability measure. Star initial-law
  correction: hub seed `(1,0)` has first-event extinction `1/(N+1)` at unit
  rates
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
  `lambda_c(Z^d)` a.s. extinction for `d>=1` (path/ring `d=1` specialization
  `lambda_c(Z)`), exact star bound `9502720/27544209<25/68<e^{-1}`, and matched
  degree/budget accounting `B=2*beta*|E|/n=beta*average_degree` (average
  per-node capacity/uniform-seed initial activation rate, not average degree or
  degree distribution: n=8 ring `C_8` avg degree `2`, `beta=B/2` vs star `S_7`
  avg degree `7/4`, `beta=4B/7`, ratio `8/7`; path `P_8` matches star in avg
  degree `7/4` and `beta=4B/7` but not degree distribution/diameter). Path/ring
  matched thresholds are `b_c=2*lambda_c(Z)` (`d=1`); ring `beta=b/2`
  size-independent; path `beta_n=b*n/(2(n-1))` size-dependent, finite-n
  critical budget `2*lambda_c(n-1)/n<b_c`, only monotone full-occupancy lower
  bound transferring.
- A7: 11 tests passed; verify_qsd 3557/0.
- B6: 16 tests passed; `verify_b6.py` 327/327 checks, 33/33 tamper probes;
  results sha `bf0cd873…`; verification sha `1f47d768…`; note sha `b2f2ee0b…`;
  README sha `24deaf73…` (superseding `b3315da2…`). Corrections verified:
  observer worlds require active link registers and live enablers for
  propagation and live endpoints for installation; direct all-live
  `(1,1,1,1)` is unreachable (`maintenance_writes_per_cycle_all_live=null`;
  max reachable live support 3 bits, computed interleaved reset cycle 3 writes)
  while relay all-live `(1,1,1,1,1)` is reachable (5 live bits, computed
  interleaved cycle 5 writes); full-reset `n+e` identity assumes interleaved
  resets and is **exact restoration**; predicate recovery has lower bound
  `n+(n-1)=2n-1` (five-site cycle exact Dijkstra 10 exact vs 9 predicate, 5
  signal propagations + 4 register reinstalls; spanning tree 9 vs 9);
  simultaneous reset is absorbing; capacity direction shows additional
  registers (larger `M`) lower tolerable decay `p` (threshold root of
  `(M-1)p+p^{M-1}=1` decreases with `M`; `p=1/16`: penultimate `k=14` at
  `M=15` has `D(14)>0`, `k=19` at `M=20` has `D(19)<0`); complete5 two
  reachable five-register goal states both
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
  diameters are frozen-register realized-subgraph diameters. Moore scope: the
  Moore bound constrains `(n,Delta,D)` by `n<=M_{Delta,D}`; at n=8, `Delta=3`
  it permits `D=2` (`M_{3,2}=10`) and excludes only `D=1` (`M_{3,1}=4<8`), so
  degree alone does not exclude diameter 2: `wagner_M8` has max degree 3 and
  supplied diameter 2 and realizes diameter 2 at all 12 registers (`M=20`),
  while path8/cycle8/grid2x4/cube_Q3 cannot reach diameter 2 by subgraph
  monotonicity (supplied diam 7,4,4,3). Executable propagation distance by
  0-1 BFS over link-install/propagation events (direct 1, relay 2; dead supplied
  link potential hop 2->1, executable remains 2); hardcoded 4-vs-5 all-live
  claim removed from README.
- C6: 8 unit OK; verify_c6 275/0.
- C7: 10 tests passed; verify_c7 16/16; commitment bundle sha `ce2c703f…d82343`.
- D6: 13 tests passed; study check PASS `8f29e0b6…6deb17`; verify 26/26;
  MD/SED separation requires damaged value 2; raw-reset shared-event
  single-input-guard MGR gives SED=MD 90/90; AND-guard seeding fails 9/64,
  1080/4096.
- D7: partial; 13 tests passed; study rc0; no verifier/data/README.
- E3 (Round-2, current corrected): 15 tests passed; `check_e3.py` 757/0;
  data sha `ad22cf8f…`; E3_README sha `6ed22b4d…`; canonical run_study
  no-runtime JSON sha `759eb147…`; `E3_MANIFEST.json` matches all 6/6 current
  artifact hashes (manifest sha `9c13e26d…`), so the earlier stale-manifest
  caveat is withdrawn. Verified: feasibility, combined-cost diamonds
  (`c(a)+c(b)<=r`), endpoints, remaining budget and causal classes preserved
  on feasible slice; only `P_UH`/`P_UC` equal conditioned unrestricted laws.
  For feasible words `w=e_0...e_{L-1}` with base prefixes `s_t` and budgeted
  prefixes `(s_t,r_t)`, `q_UE(w)=prod_t 1/|A(s_t,r_t)|`,
  `q_US(w)=prod_t 1/(|S_A(s_t,r_t)|*|A_{e_t}(s_t,r_t)|)`, completion masses
  `Q_UE,Q_US<=1` (`Q<1` exactly when positive mass terminates early), ratios
  `rho_UE=prod_t |E(s_t)|/|A(s_t,r_t)|`,
  `rho_site=prod_t |S(s_t)|/|S_A(s_t,r_t)|`,
  `rho_within=prod_t |E_{e_t}(s_t)|/|A_{e_t}(s_t,r_t)|`,
  `rho_US=rho_site*rho_within`, `Z_UE=sum_w P_UE(w)`, `Z_US=sum_w P_US(w)`,
  `q_UE=P_UE*rho_UE`, `q_US=P_US*rho_US`. Raw equality
  `q_L=P_L/Z_L` on every feasible word iff `rho_L=1/Z_L` identically (hence
  `Q_L=1`); normalized equality `q_L/Q_L=P_L/Z_L` iff `rho_L` is constant
  (then `rho_L=Q_L/Z_L`, `Q_L=rho_L Z_L`). Conditions separate for `UE`/`US`;
  constant `rho_UE` or `rho_site` does not imply constant `rho_US` because
  `rho_within` is site-dependent. C10 (1/6 vs 1/5): four independent one-shot
  events costs `1,1,2,2`, budget 3, horizon 2 gives budgeted `P_UE=P_US=1/6`
  vs conditioned `1/5` (`P_UH=P_UC=1/5`, `Q=1`, `Z=5/6`, nonconstant `rho` 1 vs
  3/2). C11 (1/2 vs 1/2): roots `a,b`, continuations `c,d` both enabled after
  either root, costs `1,1,1,2`, budget 2, horizon 2 removes `d` from every
  branch yet `Q=1`, `Z=1/2`, constant `rho_UE=rho_US=2` (`rho_site=2`,
  `rho_within=1`) gives both laws `1/2` on `ac,bc` (`TV=0`). C12 site
  branching: site 0 events `a` cost 1, `b` cost 2 mutually exclusive and site 1
  event `c` cost 1, budget 1, horizon 1; `Q=1`, constant `rho_UE=3/2` and
  `rho_site=1` but `rho_within` is `2` on `a`, `1` on `c`, so `rho_US` is 2 vs
  1; budgeted `P_US` `(1/2,1/2)` on `{a,c}` vs conditioned `(1/3,2/3)`, `P_UE`
  agrees `(1/2,1/2)` (`Z_UE=2/3`, `Z_US=3/4`). C13 early termination:
  independent one-shot `a,b` cost 1 and `c` cost 2, budget 2, horizon 2;
  feasible `{ab,ba}`, `Z=1/3`, conditioned `(1/2,1/2)`; budgeted raw
  `(1/3,1/3)`, `Q=2/3<1` (`c` first terminates at length 1 with mass `1/3`),
  constant `rho_UE=rho_site=rho_US=2` (`rho_within=1`, equals `Q/Z=2` not
  `1/Z=3`); raw weights differ from conditioned while normalized `q/Q`
  `(1/2,1/2)` matches conditioned. Latest normalization correction: fixed-
  horizon `P_UE`/`P_US` goal/hit probabilities and TV are normalized by
  completion mass `Q` at the horizon, with raw subprobability masses and `Q`
  reported separately (`P_UE_goal_raw`, `P_US_goal_raw`, `P_UE_hit_raw`,
  `P_US_hit_raw`, `completion_mass_Q_UE`, `completion_mass_Q_US`,
  `TV_raw_PUE_vs_PUH_word`, `TV_raw_PUE_vs_PUS_word`); C13 normalized
  fixed-horizon goal is `1` and normalized TV `0`, while raw goal `2/3` and
  raw TV `1/6` are retained (`Q=2/3`, `Z=1/3`, constant `rho=2`). README
  static-footprint soundness is baseline-only: `0` failures in all tested
  baseline scenarios, but priority growth-L6 has `32` path6 and `40` cycle6
  static-footprint independence failures (`16`/`16` at L5).
  Selection-information theorem normalized: `P_UE(w)=q_UE(w)/Q_UE`,
  `I_UE(w)=-log2 P_UE(w)=log2(Q_UE*B_UE(w))`,
  `b_min=min_{w in G}1/P_UE(w)=Q_UE*min_{w in G}B_UE(w)`, with exact
  certificate `1 <= p*b_min <= N_G` (equivalently `2^{-c} <= p <= N_G 2^{-c}`
  with `c=log2 b_min`; for `Q_UE=1` this reduces to the raw prefix branch
  product). Path growth L6 `1/64 <= 7/32 <= 35/64`; cycle growth L6
  `1/512 <= 11/32 <= 53/128`; path full L6
  `1/250880 <= 639417/1254400000 <= 45/50176`; cycle full L6
  `1/490000 <= 99899/88200000 <= 353/245000`. C13: `Q_UE=2/3`, raw
  `B_min=3`, normalized `b_min=2`, `p=1`, `N_G=2`, so `p*b_min=2` holds;
  raw diagnostic `p*3=3>2` is retained and flagged
  `raw_prefix_product_upper_bound_holds_exact=false`. Fixed-horizon DP gives
  normalized `P_UE_goal=P_US_goal=1`, raw `P_UE_goal_raw=P_US_goal_raw=2/3`,
  `Q_UE=Q_US=2/3`.
- E6: 11 tests passed; check_e6 302/0. E7: 10 tests; verify_e7 143/0.
- F5: 13 tests passed; check_f5 70/0; f5_results sha `97066352…`; F5_README sha
  `8c08fcd8…`; f5_study rerun regenerates identical data. Threshold equality
  `lambda*=0` is a neutral zero eigenvalue with negative trace, not linear
  instability (witness `beta=3,gamma=2,omega=0,delta_A=delta_B=1`, Jacobian
  `[[-4,4],[3,-3]]`, trace `-7`, det `0`, eigenvalues `0,-7`, eigenpairs
  `0*(1,1)`, `-7*(4,-3)`); strictly negative `lambda*` is a linear saddle at
  `lam=0`; all finite chains absorb a.s.; uniqueness numeric; mean-field
  linear-vs-quadratic caveats preserved. F6: 11 tests passed; check_f6 473/0,
  11 tamper; results sha `2fee3690…`; f6_study rerun identical. FT_ev vs
  FT_ct: event-indexed survival `P(T>h)>0` for all finite event horizons is
  split from holding-time positivity `P(tau>t)>0` for all finite `t`; the
  two-state chain has `T=1` exactly (FT_ev fails) yet `tau~Exp(q_1)=Exp(1)`
  gives `P(tau>t)=e^{-t}>0` for every finite `t` (FT_ct holds). General
  initial occupancy for `lambda<1`: `E_k[tau]=(k+1)/(2(1-lambda))`,
  `E_k[events]=[k(1+lambda)+2lambda]/(1-lambda)`; at `lambda=1/2`, `k=2`
  gives `E_tau=3`, `E_events=8` (not infinity). K vs L:
  `E[K]=2` at `lambda=1/2`; `P(L>=m)=1,1/2,3/10,41/230,697/6670,...`, first
  five sum `302/145>2`; certified `E[L] in [3335377056548115173/
  1502638653143181922, 1712972288238636105303/769350990409309144064]`
  (approx `[2.21968,2.22652]`); supermartingale certificate
  `s0=min(1/lambda,1+1/(2lambda))`, `P(L>=m)<=m*s0^{-(m-1)}`, tail bound
  `r^M((M+1)-M r)/(1-r)^2`, independent ordered-state checker; single-seed
  strict `(L2)->1` refuted at `lambda=2` (first-event death `1/5` for every
  `N>1`, `P_N(T>h)<=4/5`; coupling corrected to `N-1` recruitments with
  Poisson tail `P(Poisson(2*lambda*t)>=N-1)->0`, so
  `limsup_N P_N(tau_N>t_N)<=2/3<1`) while positive-probability diagonal
  survival, fixed-horizon positive limits, conditioning and noncommuting
  limits (`2/3` vs `0`) remain; two-state jump return exactly `2` events vs
  continuous `1/(pi_i q_i)=(1+epsilon)/epsilon`.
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
- Verification total snapshot: no unified total across all snapshots is
  asserted. The latest 18:03 UTC snapshot re-verified the targeted corrected
  F6/E3 lanes: F6 11 tests, `check_f6` 473 checks/0 errors and 11 tamper
  probes; E3 15 tests, `check_e3` 757 checks/0 errors. `f6_study.py` rerun in
  `/tmp` reproduced results sha `2fee3690…` identically; E3 `run_study.py`
  rerun in `/tmp` rc0, stored raw sha `ad22cf8f…`, rerun raw sha `b8fa32db…`
  equal except `runtime_seconds_approx`, canonical no-runtime JSON sha
  `759eb147…` identical both. Other lane counts above remain their last
  recorded snapshots, not re-run here. `VERIFICATION_ROUND3.md`
  carries the 18:03 UTC final sync snapshot superseding earlier in-file
  counts. Incomplete lanes remain A3 (py_compile only), D7 partial, G6
  code/results only, G2 note absent, and absent lanes C5/B5/B7/D5/E5/G5/F4/E1.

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
requires no install shortcut (frozen registers alone are insufficient); Moore
scope is `n<=M_{Delta,D}` only (at n=8 `Delta=3` permits `D=2`, `M_{3,2}=10`;
`wagner_M8` max degree 3 realizes diameter 2 at 12 registers, not a blanket
bounded-degree exclusion); B1
distinguishes allowed from active links (rootless fixed allowed minimum 4,
rootless active minimum 3; `F_K4_common_cap3` reaches `O_common` at 16
identically to `A_cap3`; CE2 only accessibility/repair tie). A6 star hub-seed
survival does not require macroscopic initialization (conditional binomial
leaf formation); only the leaf seed has fixed positive early-extinction
probability `1/(1+lambda)` (thresholds dimension-indexed `lambda_c(Z^d)`;
path/ring `d=1` use `lambda_c(Z)`). E3 additive preservation covers
feasibility/diamonds/endpoints/remaining budget/causal classes, not
`P_UE`/`P_US` restriction: `q_UE=P_UE*rho_UE`, `q_US=P_US*rho_US` with
completion masses `Q_UE,Q_US<=1`; raw equality on every feasible word iff
`rho_L=1/Z_L` identically (hence `Q_L=1`), normalized `q/Q` equality iff
`rho_L` is constant (then `Q_L/Z_L`); `rho_UE`, `rho_site`, `rho_within` and
`rho_US=rho_site*rho_within` are distinct, and constant event/site ratios do
not determine `P_US` (site-branching `P_US 1/2,1/2` vs conditioned `1/3,2/3`);
early termination `Q=2/3<1` separates raw `(1/3,1/3)` from conditioned
`(1/2,1/2)` while normalized `(1/2,1/2)` agrees; selection-information theorem
uses normalized `P_UE(w)=q_UE(w)/Q_UE`, `I_UE(w)=-log2 P_UE(w)` and
`b_min=min_{w in G}1/P_UE(w)=Q_UE*min_{w in G}B_UE(w)`, with certificate
`2^{-c} <= p <= N_G 2^{-c}` equivalently `1 <= p*b_min <= N_G` (C13
`Q_UE=2/3`, raw `B_min=3`, normalized `b_min=2`, `p=1`, `N_G=2`, so
`p*b_min=2` holds; raw diagnostic `p*3=3>2` retained and flagged
`raw_prefix_product_upper_bound_holds_exact=false`). E3 fixed-horizon
`P_UE`/`P_US` goal/hit probabilities and TV are normalized by completion mass
`Q`, with raw masses and `Q` reported separately (C13 normalized
`P_UE_goal=P_US_goal=1`, normalized TV `0`; raw goal `2/3`, raw TV `1/6`);
static-footprint soundness is baseline-only (`0` baseline failures,
priority growth-L6 `32` path6/`40` cycle6 failures). F5 threshold equality
`lambda*=0` is neutral (`0,-7`, trace `-7`, det `0`), not linearly unstable;
all finite chains absorb a.s.; ODE thresholds are candidate mean-field
statements. F6 separates `K` from `L` (`E[K]=2` but `E[L]~2.22` at
`lambda=1/2`), provides the supermartingale tail certificate, refutes strict
single-seed `(L2)->1` (`1/5` first-event death, `limsup<=2/3`), retains positive
probability diagonal/noncommuting statements, and separates jump-chain returns
(`2` events) from continuous `(1+epsilon)/epsilon`.
