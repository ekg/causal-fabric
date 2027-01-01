# Round 3 evidence record

*Snapshot: 2027-01-01, latest verification snapshot 21:05 UTC; HEAD `21164af3`
plus the 16 uncommitted E6/F6/B6 correction files; only the eight summary
documents modified by this sync.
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
- B6: 17 tests passed; `verify_b6.py` 332/332 checks, 35/35 tamper probes;
  results sha `bf0cd873…`; verification sha `f111d345…`; note sha `a97546a1…`;
  README sha `24deaf73…`; test_b6 sha `f6b7079f…`; verify_b6 sha `f7e09124…`.
  Corrections verified:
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
  claim removed from README. Correction record item 9 fixes the complete8
  diameter-1 `M=36` capacity formula to `35p+p^{35}<1` (theorem
  `(M-1)p+p^{M-1}<1`); the `M=15/16/20/36` formulas
  `14p+p^{14}`, `15p+p^{15}`, `19p+p^{19}`, `35p+p^{35}` are verified and
  `results.json` is unchanged. Correction record item 10 (`κ=1`/`k=0`
  connectivity price qualification): the degree-sum price `ceil((k+1)n/2)`
  applies only for `k>=1` (`κ>=2`); for `k=0` (`κ>=1`, plain connectivity) the
  exact minimum is `n−1` (a spanning tree), not `ceil(n/2)` (complete8
  connectivity price 7 not 4; K5/K6/K8 `κ=1` minima 4/5/7); the exact
  register-price table adds a `κ>=1` column (n=8 all 7, n=6 all 5);
  `complete_graph_witnesses` cover only `κ=2,3`; the Harary caveat is range
  `2<=κ<n`, not `κ=1`; verifier checks `kappa1_spanning_tree:complete8`,
  `kappa1_spanning_tree:cycle8`, `kappa23_complete8_values`,
  `complete_kappa1_n_minus_1`, `complete_witnesses_scope_kappa_ge_2`; tamper
  probes `kappa=1 complete8 price 7->4` and `kappa=1 cycle8 price 7->4`; test
  `test_kappa1_connectivity_price_is_n_minus_1`.
- C6: 8 unit OK; verify_c6 275/0.
- C7: 10 tests passed; verify_c7 16/16; commitment bundle sha `ce2c703f…d82343`.
- D6: 13 tests passed; study check PASS `8f29e0b6…6deb17`; verify 26/26;
  MD/SED separation requires damaged value 2; raw-reset shared-event
  single-input-guard MGR gives SED=MD 90/90; AND-guard seeding fails 9/64,
  1080/4096.
- D7: partial; 13 tests passed; study rc0; no verifier/data/README.
- E3 (Round-2, current corrected): 17 tests passed; `check_e3.py` 818/0;
  data sha `22f3ddf4…` (770,226 bytes); E3_README sha `e2b27436…` (80,319
  bytes); e3_core sha `2979148b…`; run_study sha `6f21fbb8…`; check_e3 sha
  `ffc0eea7…`; test_e3 sha `e6433835…`; new
  `horizon_vs_feasible_mass_distinction` JSON block; `E3_MANIFEST.json`
  refreshed and matches all 6/6 current artifact hashes plus historical
  Round2 note hash `4e0b184d…` (manifest sha `f46dbb94…`); the Round-2 E3
  note remains intentionally historical (sha `4e0b184d…`, 245 words; no
  C10-C14/four-convention wording). Verified: feasibility, combined-cost
  diamonds (`c(a)+c(b)<=r`), endpoints, remaining budget and causal classes
  preserved on the feasible slice; fixed-horizon `P_UH`/`P_UC` equal the
  unrestricted laws conditioned on the feasible slice. Four fixed-horizon
  objects are distinguished: raw unrestricted weights `P^raw_L` with mass
  `Z_L=sum_{w in H_L^R} P^raw_L(w)`, normalized conditional
  `P^cond_L=P^raw_L/Z_L`, raw sequential budgeted weights `q_L` with
  completion mass `Q_L=sum_{w in H_L^R} q_L(w)<=1`, and normalized sequential
  `q^norm_L=q_L/Q_L`. `Z_L` is the raw unrestricted feasible-slice mass: the
  probability the unrestricted local law produces a length-`L` word in
  `H_L^R`, i.e. reaches horizon `L` AND stays within the resource budget at
  every prefix; it is NOT the bare horizon-completion mass and NOT merely
  "no branch stops before `L`" (`Z_L=1` iff every unrestricted branch reaches
  horizon `L` and stays resource-feasible through `L`). `Q_L` is the budgeted
  sequential completion mass under budgeted local selection; the two are
  different laws/events and need not agree. Exact horizon-versus-feasible-mass
  witnesses: C10 base horizon mass `1` (both UE/US), `Z=5/6`, `Q=1`; C11 `1`
  vs `Z=1/2`, `Q=1`; C12 `1` vs `Z_UE=2/3`, `Z_US=3/4`, `Q=1`; C13 `1` vs
  `Z=1/3`, `Q=2/3`; C14 dead-end control base horizon=`Z=Q=1/2` (budget
  non-binding). Ratios
  `rho_UE=prod_t |E_t|/|A_t|`, `rho_site=prod_t |S_t|/|S_A,t|`,
  `rho_within=prod_t |E_{e_t,t}|/|A_{e_t,t}|`, `rho_US=rho_site*rho_within`;
  exact identities `q_UE=P^raw_UE*rho_UE`, `q_US=P^raw_US*rho_US`,
  `q^norm_L=P^cond_L*rho_L*(Z_L/Q_L)`. Raw sequential equals conditioned iff
  `rho_L=1/Z_L` identically (hence `Q_L=1`); normalized sequential equals
  conditioned iff `rho_L` is constant (value `Q_L/Z_L`). Conditions separate
  for `UE`/`US`; constant `rho_UE` or `rho_site` does not imply constant
  `rho_US`. Local event/site clocks implement only raw sequential selection up
  to stopping at the horizon or early termination; conditioning on completion
  `Q_L` or unrestricted mass `Z_L` requires global post-selection/
  renormalization (`P_UH`/`P_UC` require global counting). C10 (1/6 vs 1/5),
  C11 (1/2 vs 1/2), C12 site branching (`P_US` `(1/2,1/2)` vs conditioned
  `(1/3,2/3)`, `P_UE` agrees `(1/2,1/2)`) and C13 early termination (`Q=2/3`,
  `Z=1/3`, raw `(1/3,1/3)` vs conditioned `(1/2,1/2)`, normalized agrees,
  constant `rho=2=Q/Z`) are preserved. **C14** restricted path6 horizon/budget
  5 action subset `{catalyze_3,grow_0,grow_2,nucleate_1,role_2,role_4}` has
  four legal goal words, dead-end prefixes of total mass `1/2`, `Q=Z=1/2`,
  budget never binds, `rho_UE=rho_site=rho_within=rho_US=1`; raw UE
  `{1/6,1/6,1/12,1/12}`, normalized/conditioned UE `{1/3,1/3,1/6,1/6}`, raw
  US `{1/4,1/8,1/16,1/16}`, normalized/conditioned US `{1/2,1/4,1/8,1/8}`. On
  a raw-`1/6` word `q_UE=1/6=(1/6)*1` and
  `q^norm_UE=1/3=(1/3)*1*(1/2)/(1/2)`; mixing `q_raw=P^cond*rho` would
  falsely assert `1/6=1/3`. The compact `horizon_vs_feasible_mass_distinction`
  JSON block records these executable C10-C14 witnesses.
  Selection-information theorem normalized:
  `P_UE(w)=q^norm_UE(w)`, `I_UE(w)=-log2 P_UE(w)=log2(Q_UE*B^seq_UE(w))`,
  `b_min=Q_UE*min B^seq_UE(w)`, certificate `1<=p*b_min<=N_G`; path growth L6
  `1/64<=7/32<=35/64`, cycle growth L6 `1/512<=11/32<=53/128`, C13 raw
  `p*3=3>2` and C14 raw `p*6=6>4` flagged
  `raw_prefix_product_upper_bound_holds_exact=false`. Fixed-horizon DP gives
  normalized goal `1` (C13/C14 goal hit), raw `P_UE_goal_raw=P_US_goal_raw`
  `2/3` (C13), `Q=2/3` (C13) and `1/2` (C14), with raw/hit/TV fields retained
  separately under completion-mass normalization. README static-footprint
  soundness is baseline-only: `0` failures in tested baseline scenarios, but
  priority growth-L6 has `32` path6 and `40` cycle6 static-footprint
  independence failures (`16`/`16` at L5).
- E6: 19 tests passed; check_e6 525 checks/0 failures (21 display floats,
  14 tamper probes rejected); data sha `0dbbe922…`; E6_README sha `a2c4fc0b…`;
  E6_MANIFEST 6/6 artifact hashes (manifest sha `39aa6f12…`) + historical note
  `c655591b…`. README framework defines `P^raw_UE`/`P^raw_US` as raw
  branch-product weights: probability laws only on maximal terminal histories
  or fixed-length sets with no early termination; fixed-horizon early-termination
  sets are subprobability weights with completion masses `Z_UE,Z_US<=1`;
  `P_UH` normalized; `P^cond=P^raw/Z` when normalized. Executable
  `raw_weight_dicts`, `law_dicts(records, normalize=False)` accepts
  subprobabilities `(0,1]` (`normalize=True` gives conditional laws),
  `normalized_law_dicts`, `fixed_horizon_law_summary`; policy evaluator now
  supports early termination: `policy_histories` drops early-terminated
  branches before the horizon and records completion/early-termination
  mass/stats (`history_count`, `completion_mass`, `early_termination_mass`,
  `early_termination_deficit`, `early_terminated_branches`), with
  `policy_completion_mass`, and `policy_law`/`policy_goal_law` default to raw
  subprobability weights with `normalize=True` giving completion-conditioned
  laws. `W_ladder(4,2)` horizon 4 evaluated by both uniform UE/US kernels
  yields exactly two length-4 words (all-good goal plus last-stage poison),
  raw `P=1/16` each, total/completion mass `1/8`, early-termination mass/
  deficit `7/8` (dropped stage0/1/2 poison branches masses `1/2,1/4,1/8`),
  normalized `P^cond=1/2` each, raw goal mass `1/16`, completion-conditioned
  goal probability `1/2`, and goal-conditional mass `1` on the unique goal
  word; terminal-history calculation `q=1/16` and KL `log2 16` remains valid;
  new JSON block `fixed_horizon_early_termination_ladder4` with 14 tamper
  probes. Corrected scheduler ordering `q_UH < q_US < q_UE` everywhere
  (`W_tri`: `3/5 < 5/8 < 2/3`; forcing costs `log2(3/2) < log2(8/5) <
  log2(5/3)`; `W_site` reverses `1/2 > 1/3=1/3`, so no universal ordering).
  `W_flag` has five executable states (three decision: initial `0`,
  first-event memory `1/2`; two terminal: goal `3`, fail `4`); the one-bit
  reading counts only first-event memory states `1/2`, with separate initial
  decision phase contributing `(1/3)log2(32/27)` bits, state `1` `0`, state `2`
  `1/3` bit, total `log2(4/3)`; `W_flag_build` six states same KL. Other E6
  results preserved (`W_raw` 2 bits, `W_depth` P_UH non-consistency, token
  bound, `W_ladder`, `W_charge`, `W_reuse(r)`). E7: 10 tests; verify_e7 143/0.
- F5: 13 tests passed; check_f5 70/0; f5_results sha `97066352…`; F5_README sha
  `8c08fcd8…`; f5_study rerun regenerates identical data. Threshold equality
  `lambda*=0` is a neutral zero eigenvalue with negative trace, not linear
  instability (witness `beta=3,gamma=2,omega=0,delta_A=delta_B=1`, Jacobian
  `[[-4,4],[3,-3]]`, trace `-7`, det `0`, eigenvalues `0,-7`, eigenpairs
  `0*(1,1)`, `-7*(4,-3)`); strictly negative `lambda*` is a linear saddle at
  `lam=0`; all finite chains absorb a.s.; uniqueness numeric; mean-field
  linear-vs-quadratic caveats preserved. F6: 20 tests passed; check_f6 831/0,
  27 tamper; results sha `888e7065…`; note sha `8ebbf6b6…`; f6_core sha
  `5bf40ac5…`; f6_study sha `ce871d64…`; check_f6 sha `c5ce5829…`; test_f6 sha
  `fe285f67…`; new rational `persistence_definition_witnesses` L0-L5/L4a-L4b
  block and `markov_t_N_4_pow_N_witness` in results.json. L0-L5 definition
  texts separate event-indexed horizons h>=1
  from continuous-time horizons t>0 (L1 excludes h=0/t=0 as vacuous): L0
  finite-N absorption; L1 fixed-horizon limit exists and is positive (strong
  form 1); L2 growing-horizon metastability requires limit 1 and may use
  N-dependent initial laws (positive-probability diagonal p with 0<p<1, or
  limsup<=p<1, explicitly NOT L2); L3 infinite-volume survival; L4a positive
  asymptotic marginal (`limsup_{t} P_inf(site active at t)>0` or nontrivial
  upper invariant law) and L4b pathwise local survival = arbitrarily late
  activity (`P_inf(for every finite T exists t>T with site active)=1` /
  `sup{active time}=infinity` a.s.; event-indexed analog: for every finite n
  exists m>n active at event m a.s., i.e. active at arbitrarily large event
  indices a.s.), inequivalent with neither implying the other in general and no
  unqualified L4 label; "infinitely many times" is NOT equivalent to
  "arbitrarily late times" in continuous time because the bounded interval
  `[0,D_i)` contains infinitely/uncountably many times a.s. but has finite
  supremum `D_i<infinity`; L5 iterated-limit asymmetry. Event-indexed jump
  chain/T/FT_ev/E[T]/recurrence are defined only for finite-state finite-rate
  worlds with 0<q(x)<∞ (next jump exists); FT_ev `P(T>h)>0` for all finite
  event horizons is split from continuous-time FT_ct `P(tau>t)>0` for all
  finite `t` (two-state has `T=1`, FT_ev fails, yet `tau~Exp(1)` gives
  `P(tau>t)=e^{-t}>0`). Death-only full occupancy on `Z` has
  `q(x_0)=sum_{i in Z}1=∞`, undefined `p`, no first event, and `T`/FT_ev/E[T]
  undefined (not `=1`); only continuous-time survival is recorded
  (`P(tau>t)=1` all finite t, `P(tau=∞)=1`, every fixed site dies a.s.,
  finite-window `P(all W inactive at ln2)=2^{-|W|}`); both L4a and L4b fail for
  this death-only witness: marginal `e^{-t}->0` (`1/2` at ln2), and each fixed
  site's active-time set is exactly the bounded interval `[0,D_i)` with
  `D_i<∞` a.s., which contains infinitely/uncountably many times with
  probability `1` (`contains_infinitely_many_times=true`,
  `P_active_at_infinitely_many_times="1"`) but has finite supremum
  (`sup_active_time_finite_a_s=true`), so `P_active_at_arbitrarily_late_times="0"`
  and `L4b_satisfied=false`; "infinitely many times" is NOT equivalent to
  "arbitrarily late times". Finite-capacity N-site
  full-occupancy family is separate: finite total rate N, jump chain exists,
  `T_N=N` deterministically, `P(T_N>h)=1` for h<N and 0 for h>=N,
  `P(tau_N>ln2)=1-2^{-N}`, `E[tau_N]=H_N`; it realizes continuous-time
  L2->1 via the explicit rational sequence `N_m=m^2`, `t_m=log m`
  (`P(tau_{N_m}>t_m)=1-(1-1/m)^{m^2}->1` with exact bound
  `0<=(1-1/m)^{m^2}<=2^{-m}->0`), alongside deterministic `T_N=N` (so L0
  holds and event-indexed L2 holds trivially via `h_N=N-1`); different
  model/initial law from the single-seed colony, no event-indexed
  infinite-system limit claimed. General initial
  occupancy `lambda<1`: `E_k[tau]=(k+1)/(2(1-lambda))`,
  `E_k[events]=[k(1+lambda)+2lambda]/(1-lambda)` (lambda=1/2,k=2: E_tau=3,
  E_events=8). K vs L tails/bracket, single-seed L2 refutation in both forms
  (first-event death 1/5, limsup<=2/3 upper bound only, not convergence;
  t_N=4^N exact Markov `P_N(tau_N>4^N)<=(2^N-1)/4^N->0`, rational witness
  N=1..8, strictly decreasing `<=2^{-N}`), positive-probability diagonal
  (limit `2/3`; existence-only for a specially chosen diagonal sequence, not
  universal convergence; explicitly NOT L2)/fixed horizon/conditioning/
  noncommuting limits (2/3 vs 0), and jump vs continuous returns (2 events vs
  (1+epsilon)/epsilon) preserved.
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
  asserted. The latest 21:05 UTC snapshot re-verified the targeted corrected
  E6/F6/B6 lanes: E6 19 tests, `check_e6` 525/0 (21 floats, 14 tamper probes
  rejected); F6 20 tests, `check_f6` 831/0, 27 tamper probes; B6 17 tests,
  `verify_b6` 332/332, 35/35 tamper probes (checkers/tests run read-only with
  `PYTHONDONTWRITEBYTECODE=1` and pytest `-q -p no:cacheprovider`; study
  reruns were not run in this sync). Other lane counts above remain their last
  recorded snapshots, not re-run here. `VERIFICATION_ROUND3.md` carries the
  21:05 UTC final sync snapshot superseding earlier in-file counts.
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
states only (M=36 complete8 diameter-1 formula is `35p+p^{35}<1`, theorem
`(M-1)p+p^{M-1}<1`); effective propagation distance is measured from the current live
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
path/ring `d=1` use `lambda_c(Z)`). E3 additive preservation covers feasibility/diamonds/endpoints/remaining
budget/causal classes, not `P_UE`/`P_US` restriction: four fixed-horizon
objects `P^raw_L` (mass `Z_L=sum_{w in H_L^R} P^raw_L(w)`),
`P^cond_L=P^raw_L/Z_L`, raw sequential `q_L` (completion mass `Q_L`),
normalized `q^norm_L=q_L/Q_L`; `Z_L` is the raw unrestricted feasible-slice
mass = probability unrestricted local law produces length-L word in H_L^R
(reaches horizon L AND stays within budget at every prefix), NOT bare
horizon-completion mass and NOT merely "no branch stops before L"; `Q_L` is
the budgeted sequential completion mass under budgeted local selection
(different law/event; Z_L and Q_L differ: C10 base horizon 1 both UE/US,
Z=5/6,Q=1; C11 1 vs Z=1/2,Q=1; C12 1 vs Z_UE=2/3,Z_US=3/4,Q=1; C13 1 vs
Z=1/3,Q=2/3; C14 dead-end control base horizon=Z=Q=1/2 budget non-binding;
`horizon_vs_feasible_mass_distinction` JSON block). Identities
`q_UE=P^raw_UE*rho_UE`, `q_US=P^raw_US*rho_US` and
`q^norm_L=P^cond_L*rho_L*(Z_L/Q_L)`; raw equality iff `rho_L=1/Z_L`
identically (hence `Q_L=1`); normalized equality iff `rho_L` constant (value
`Q_L/Z_L`); `rho_UE`, `rho_site`, `rho_within` and
`rho_US=rho_site*rho_within` are distinct, and constant event/site ratios do
not determine `P_US` (site branching `P_US 1/2,1/2` vs conditioned `1/3,2/3`).
Local clocks implement only raw sequential selection up to horizon/early
termination; conditioning on `Q_L` or `Z_L` is global post-selection/
renormalization. E6's raw weight framework likewise treats `P^raw_UE`/`P^raw_US`
as raw branch-product weights: probability laws only on maximal terminal
histories or fixed-length sets with no early termination, subprobabilities with
completion masses `Z_UE,Z_US<=1` on fixed-horizon early-termination sets,
`P_UH` normalized, `P^cond=P^raw/Z` when normalized (`raw_weight_dicts`,
`law_dicts(records, normalize=False)`, `normalized_law_dicts`,
`fixed_horizon_law_summary`); policy evaluator early termination
(`policy_histories` drops early-terminated branches and records completion/
early-termination mass/stats, `policy_completion_mass`, `policy_law`/
`policy_goal_law` raw subprobability defaults with `normalize=True`
completion-conditioned); `W_ladder(4,2)` horizon 4 evaluated by both uniform
UE/US kernels yields two length-4 words raw `1/16` each, total/completion mass
`1/8`, early-termination mass/deficit `7/8` (dropped stage0/1/2 poisons
`1/2,1/4,1/8`), `P^cond` `1/2` each, raw goal mass `1/16`,
completion-conditioned goal probability `1/2`, goal-conditional mass 1 on the
unique goal word, while terminal-history `q=1/16` and KL `log2 16` remain
valid.
C14 restricted path6 horizon/budget 5 has `Q=Z=1/2`, dead-end
mass `1/2`, `rho=1`, raw UE `1/6` vs normalized/conditioned `1/3`, and the
mixed reading `q_raw=P^cond*rho` fails; C13 early termination `Q=2/3<1`
separates raw `(1/3,1/3)` from conditioned `(1/2,1/2)` while normalized agrees.
Selection-information theorem uses `P_UE(w)=q^norm_UE(w)`,
`I_UE(w)=-log2 P_UE(w)`, `b_min=Q_UE*min B^seq_UE(w)`, certificate
`1<=p*b_min<=N_G`; C13 raw `p*3=3>2` and C14 raw `p*6=6>4` are flagged
`raw_prefix_product_upper_bound_holds_exact=false`. E3 fixed-horizon
goal/hit/TV are normalized by completion mass `Q`, with raw masses and `Q`
reported separately; static-footprint soundness is baseline-only (`0` baseline
failures, priority growth-L6 `32` path6/`40` cycle6 failures). F5 threshold
equality `lambda*=0` is neutral (`0,-7`, trace `-7`, det `0`), not linearly
unstable; all finite chains absorb a.s.; ODE thresholds are candidate
mean-field statements. F6 event-indexed jump chain/T/FT_ev/E[T]/recurrence are
defined only for finite-state finite-rate worlds with 0<q(x)<∞; L0-L5
definition texts separate event-indexed h>=1 from continuous t>0, L1 excludes
h=0/t=0, L2 requires limit 1 and may use N-dependent initial laws, and a
positive-probability diagonal p<1 is explicitly NOT L2; L4a positive asymptotic
marginal and L4b pathwise local survival = arbitrarily late activity are
inequivalent and both fail for the death-only witness (marginal `e^{-t}->0`,
`1/2` at ln2; active-time set `[0,D_i)` contains infinitely/uncountably many
times with probability 1 but has finite supremum `D_i<∞` a.s., so
`P_active_at_arbitrarily_late_times="0"` and `L4b_satisfied=false`;
`contains_infinitely_many_times=true`, `P_active_at_infinitely_many_times="1"`,
`sup_active_time_finite_a_s=true`; "infinitely many times" NOT equivalent to
"arbitrarily late times"; no unqualified L4 label);
death-only
full occupancy on `Z` has q=∞, undefined p, no first event and undefined
T/FT_ev (continuous-time survival only: `P(tau>t)=1`, `P(tau=∞)=1`, every
fixed site dies a.s., finite-window `2^{-|W|}` at ln2); finite-capacity N-site
full-occupancy is separate (`T_N=N`, `P(tau_N>ln2)=1-2^{-N}`, `E[tau_N]=H_N`,
realizes continuous-time L2->1 via `N_m=m^2`, `t_m=log m`,
`P=1-(1-1/m)^{m^2}->1` with bound `<=2^{-m}`, alongside deterministic
`T_N=N`; no event-indexed infinite-system limit).
F6 separates K from L (`E[K]=2` but `E[L]~2.22` at `lambda=1/2`), provides the
supermartingale tail certificate, preserves general initial-occupancy
formulas, refutes strict single-seed L2 in both forms (first-event death
`1/5`, `limsup<=2/3` upper bound only, not convergence; `t_N=4^N` Markov
`(2^N-1)/4^N->0` witness N=1..8 strictly decreasing `<=2^{-N}`), retains
positive-probability diagonal (limit 2/3; existence-only for a specially chosen
diagonal sequence, not universal convergence; explicitly NOT L2)/noncommuting
statements, and separates jump-chain returns (`2` events) from continuous
`(1+epsilon)/epsilon`.
