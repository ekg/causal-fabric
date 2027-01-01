# Round 3 discoveries and open questions

## Findings

- **Finite-state extinction is structurally general, but lifetime laws are not
  universal.** A5/A7 give exact transient-block survival/QSD identities and
  certified small-model spectra; A6 gives an exact damage/renewal trichotomy by
  `gamma=alpha-beta` for declared count-renewal models. At `gamma=0` the exact
  mean carries the `1/lambda` factor: `E1(n)=(1/delta) sum_{j=1}^n
  lambda^{j-1}/j^alpha -> Li_alpha(lambda)/(delta lambda)` for `lambda<1`;
  `alpha=beta=0,delta=1,lambda=1/2` gives `2(1-2^{-n})->2`, not `1`. Critical
  transfer is restricted to full-occupancy boxes; a single finite seed at
  `lambda=lambda_c(Z^d)` dies a.s. for all `d>=1` (path/ring `d=1`
  specialization `lambda_c(Z)=lambda_c(Z^1)`), and critical complete-graph
  scaling is single-seed `~(1/2)log n` vs full-occupancy `Theta(sqrt n)`.
  Infinite-volume claims are initial-law explicit: full-occupancy `Z^d` has
  `P^V(tau=inf)=1` for every `lambda>=0`; fixed-site infection probability
  tends to 0 for `lambda<=lambda_c(Z^d)`, while for `lambda>lambda_c(Z^d)` the
  full-occupancy law converges to a nontrivial stationary distribution with
  positive fixed-site density (not necessarily full occupancy). Matched-budget
  degree accounting is preserved: `B=2*beta*|E|/n=beta*average_degree` matches
  average per-node capacity/uniform-seed initial activation rate, not average
  degree or degree distribution (n=8 ring `C_8` avg degree `2`, `beta=B/2` vs
  star `S_7` avg degree `7/4`, `beta=4B/7`, ratio `8/7`; path `P_8` matches
  star in avg degree `7/4` and `beta=4B/7` but not degree distribution/
  diameter); path/ring matched thresholds are `b_c=2*lambda_c(Z)` (`d=1`), ring
  `beta=b/2` size-independent, path `beta_n=b*n/(2(n-1))` size-dependent with
  finite-n critical budget `2*lambda_c(n-1)/n<b_c` and only the monotone
  full-occupancy lower bound transferring. The `K_n` caution is preserved:
  finite-`n` statements only, no locally finite infinite `K_n` limit, and the
  mean-field ODE/density is a moment closure, not a probability measure. On
  the star, initial law is seed-location dependent: hub seed `(1,0)` has
  first-event extinction `1/(N+1)` at unit rates (`1/(1+lambda*N)` general)
  vs leaf seed `(0,1)` `1/2` (`1/(1+lambda)` general), independent of `N`;
  conditional on hub survival over any fixed positive interval `[0,t]`,
  `L_t ~ Bin(N,p_t)` with
  `p_t=(beta/(beta+delta))(1-e^{-(beta+delta)t})>0`, so a macroscopic leaf
  population forms w.h.p., and the earlier claim that macroscopic
  initialization is necessary for hub-seed high-probability exponential
  survival is withdrawn. For a leaf seed the fixed `1/(1+lambda)`
  early-extinction precludes unconditional `P_n(tau>e^{bn})->1` (Jo's Theorem
  2.1 is stated for macroscopic leaf occupancy). The exact star single-seed
  bridge bound is `9502720/27544209<25/68<e^{-1}`. Finite `rho<1` still
  absorbs, so exponential finite lifetimes are metastability, not persistence.
- **Geometry is made and paid for in writes, but is not universally idle.**
  B1/B4/B6 show exact register formation/maintenance costs, writable-vs-blocked
  damage separation, and cases where geometry is idle under writable minimal
  damage. B1 distinguishes allowed links (potential pairs) from active links
  (realized registers): exhaustive 64-subset enumeration gives four labeled
  vertex-transitive allowed-link sets reaching `O_common` (three labeled C4
  with 4 allowed links; K4 with 6; two isomorphism classes), so rootless
  fixed allowed-link minimum is 4 while rootless active minimum is 3; under
  active-link cap 3, `F_K4_common_cap3` (all 6 pairs allowed, <=3 active)
  reaches `O_common` at cost 16 identically to `A_cap3` (16/34/43/17 across
  high_nucleation/high_formation/high_communication/balanced), whereas
  `F_C4_cap3`, `F_K4_strict_cap3` and cap<=2 fail; CE2 is corrected:
  `F_star0::star3` ties `A::star3` in accessibility (16) and star repair
  profile (min 2, avg 5/2, max 4) but not in lifetime (295.0425 vs 2307.2046
  expected events under high_nucleation); only accessibility/repair tie. B4
  carries an explicit `first_distinction_available` history phase:
  `seed_i` is enabled only on the empty history at the initial all-zero state;
  after any event, including extinction, all seeds are disabled; a resumed
  replay from any supplied state starts `post_first_event`; the auditor word
  `seed_0,form_01,decay_node_0,seed_1,conduct_1_to_0,renew_01` is rejected at
  zero-indexed step 3 (`seed_1`) on all topologies. Conduct-only accessibility
  and the full six-kind alphabet are preserved (intact pair reports zero
  enabled conducts and accessibility 0, not hop distance 1). B6 separates
  potential graph, realized active-pathway hop metrics, and executable
  conduct-only accessibility; observer worlds require active link registers
  and live enablers for propagation and live endpoints for installation.
  Direct all-live is unreachable (all-live maintenance null; max reachable
  support 3 bits, computed interleaved reset cycle 3 writes); relay all-live
  is reachable (5 bits, 5 writes). The full-reset `n+e` identity requires the
  interleaved-reset assumption and is an exact-restoration identity;
  simultaneous all-live reset is absorbing. Predicate recovery has lower bound
  `n+(n-1)=2n-1` regardless of `e>=n-1`: on the five-site cycle (`n=e=5`, ten
  initially live bits) exact Dijkstra gives 10 writes for exact restoration vs
  9 for predicate recovery (5 signal propagations + 4 register reinstalls),
  while a spanning tree (`e=n-1`) gives 9 vs 9. Effective propagation distance
  is measured from the current live source set `L(s)`:
  `D_prop(s,v)=min_{u in L(s)} d_H(u,v)`, with
  `D_cons(s,v)<=D_prop(s,v)<=d_H(u0,v)`; source-specific equality requires
  `u0` to be a nearest live source (e.g. `L(s)={u0}`), and executable equality
  additionally requires no install shortcut (sufficient: frozen registers/
  prop-only alphabet). Reachable damaged complete5 `P_5` examples: unique
  live source `{0}` graph 4 / prop-only 4 / constructive 2 via
  `install:3,prop:3:4`; live sites `{0,3}` graph `d_H(0,4)=4` / prop-only
  and constructive 1 via `prop:9:4`; frozen registers alone are insufficient.
  Diameter-frontier and Hamiltonian diameters are frozen-register
  realized-subgraph diameters. Moore scope: the Moore bound constrains
  `(n,Delta,D)` by `n<=M_{Delta,D}`; at n=8, `Delta=3` it permits `D=2`
  (`M_{3,2}=10`) and excludes only `D=1` (`M_{3,1}=4<8`), so degree alone does
  not exclude diameter 2: `wagner_M8` has max degree 3 and supplied diameter 2
  and realizes diameter 2 at all 12 registers (`M=20`), while
  path8/cycle8/grid2x4/cube_Q3 cannot reach diameter 2 by subgraph monotonicity
  (supplied diam 7,4,4,3). Geometry is not
  universally idle under writable damage: on complete5 two reachable
  five-register goal states both constructed in 9 events require 0 vs 1 repair
  after breaking edge (3,4) (non-bridge vs bridge). Vertex-connectivity
  register-price qualification (correction record item 10): the degree-sum
  price `ceil((k+1)n/2)` applies only for `k>=1` (`κ>=2`); for `k=0` (`κ>=1`,
  plain connectivity) the exact minimum is `n−1` (a spanning tree), not
  `ceil(n/2)` (complete8 connectivity 7 not 4; K5/K6/K8 `κ=1` minima 4/5/7);
  the exact register-price table adds a `κ>=1` column (n=8 all 7, n=6 all 5);
  `complete_graph_witnesses` cover only `κ=2,3`; the Harary caveat is range
  `2<=κ<n`, not `κ=1`. Added verifier checks `kappa1_spanning_tree:complete8`,
  `kappa1_spanning_tree:cycle8`, `kappa23_complete8_values`,
  `complete_kappa1_n_minus_1`, `complete_witnesses_scope_kappa_ge_2`, tamper
  probes `kappa=1 complete8 price 7->4`/`kappa=1 cycle8 price 7->4`, and test
  `test_kappa1_connectivity_price_is_n_minus_1`. Executable propagation
  distance is exact 0-1 BFS over link-install and propagation events (direct 1,
  relay 2; a dead supplied link changes potential hop 2->1 while executable
  propagation stays 2). B6's maintenance-capacity condition
  applies to non-full states `1<=k<=M-1`: interior `D(k)=1-pk-p^k` for
  `1<=k<M`; all non-full states have positive drift iff
  `(M-1)p+p^{M-1}<1` (~`p<1/(M-1)`); full occupancy always has
  `D(M)=1-pM-p^M-(1-p)^M<=-p^M<0`. Correction record item 9 fixes the
  complete8 diameter-1 `M=36` capacity formula to `35p+p^{35}<1` (theorem
  `(M-1)p+p^{M-1}<1`); the `M=15/16/20/36` formulas
  `14p+p^{14}`, `15p+p^{15}`, `19p+p^{19}`, `35p+p^{35}` are verified and
  `results.json` is unchanged. Additional registers (larger `M`) lower the
  tolerable decay probability `p` (threshold root of `(M-1)p+p^{M-1}=1`
  decreases with `M`; at `p=1/16`, penultimate `k=14` at `M=15` has `D(14)>0`
  while `k=19` at `M=20` has `D(19)<0`). The current "self-built" models still
  activate registers on supplied potential edges. B6 verification: 332/332
  checks, 35/35 tamper probes, 17 tests; results sha `bf0cd873…`, verification
  sha `f111d345…`, note sha `a97546a1…`, README sha `24deaf73…`, test_b6 sha
  `f6b7079f…`, verify_b6 sha `f7e09124…`.
- **Blinded discovery produced honest negatives and measurement boundaries.**
  C6 out-of-sample n=7/8 finds the Round-2 DYN target rare (`320/5760`;
  `P_DYNAMIC_CORE=0/5936`) and definition-dependent; C7 finds an 18-feature
  1-NN reaches 129/132/132/129, refuting strong surface-feature impossibility,
  and reveals provenance leaks and duplicate train/query tables.
- **Necessity needs tautology-free operational tests.** D6 separates
  maintenance/self-enabling depth and source-SCC structure; the separation is
  enabled by damaged value 2 (distinct generation `0->1` and repair `2->1`
  rules), while raw reset `1->0` with shared events gives `SED=MD` in all 90
  single-input-guard MGR worlds (`n=2,3,4`); AND-guard seeding fails in `9/64`
  (`n=3`) and `1080/4096` (`n=4`). D7 gives nine tautology-free criteria and
  fake-core counterexamples.
- **Scheduler information is baseline-relative and resource arithmetic is
  subtle.** E3's corrected additive-resource theorem preserves feasibility,
  combined-cost diamonds (`c(a)+c(b)<=r`), endpoints, remaining budget and
  causal classes on the feasible slice, with only `P_UH`/`P_UC` equal to
  conditioned unrestricted laws. Four fixed-horizon objects are distinguished:
  raw unrestricted `P^raw_L` with mass `Z_L=sum_{w in H_L^R} P^raw_L(w)`,
  normalized conditional `P^cond_L=P^raw_L/Z_L`, raw sequential budgeted `q_L`
  with completion mass `Q_L=sum_{w in H_L^R} q_L(w)<=1`, and normalized
  sequential `q^norm_L=q_L/Q_L`. `Z_L` is the raw unrestricted feasible-slice
  mass: the probability the unrestricted local law produces a length-`L` word
  in `H_L^R`, i.e. reaches horizon `L` AND stays within the resource budget at
  every prefix; it is NOT bare horizon completion and NOT merely "no branch
  stops before `L`" (`Z_L=1` iff every unrestricted branch reaches horizon
  `L` and stays resource-feasible through `L`). `Q_L` is the budgeted
  sequential completion mass under budgeted local selection; the two are
  different laws/events and need not agree. Exact horizon-vs-feasible-mass
  witnesses: C10 base horizon mass `1` (both UE/US), `Z=5/6`, `Q=1`; C11 `1`
  vs `Z=1/2`, `Q=1`; C12 `1` vs `Z_UE=2/3`, `Z_US=3/4`, `Q=1`; C13 `1` vs
  `Z=1/3`, `Q=2/3`; C14 dead-end control base horizon=`Z=Q=1/2` (budget
  non-binding); the compact `horizon_vs_feasible_mass_distinction` JSON block
  records these executable witnesses. Ratios `rho_UE=prod_t |E_t|/|A_t|`,
  `rho_site=prod_t |S_t|/|S_A,t|`, `rho_within=prod_t |E_{e_t,t}|/|A_{e_t,t}|`,
  `rho_US=rho_site*rho_within`; identities `q_UE=P^raw_UE*rho_UE`,
  `q_US=P^raw_US*rho_US` and `q^norm_L=P^cond_L*rho_L*(Z_L/Q_L)`. Raw
  sequential equals conditioned iff `rho_L=1/Z_L` identically (hence
  `Q_L=1`); normalized sequential equals conditioned iff `rho_L` is constant
  (value `Q_L/Z_L`); conditions separate for `UE`/`US`, and constant `rho_UE`
  or `rho_site` does not imply constant `rho_US` because `rho_within` is
  site-dependent. Local event/site clocks implement only raw sequential
  selection up to stopping at the horizon or early termination; conditioning
  on completion `Q_L` or unrestricted mass `Z_L` requires global
  post-selection/renormalization (`P_UH`/`P_UC` require global counting).
  C10 (1/6 vs 1/5): costs `1,1,2,2`, budget 3, horizon 2; `Q=1`, `Z=5/6`,
  nonconstant `rho` 1 vs 3/2. C11 (1/2 vs 1/2): `Q=1`, `Z=1/2`, constant
  `rho_UE=rho_US=2` (`rho_site=2`, `rho_within=1`), both laws `1/2` on
  `ac,bc` (`TV=0`). C12 site branching: `Q=1`, constant `rho_UE=3/2` and
  `rho_site=1`, but `rho_within` is `2` on `a` and `1` on `c`, so `rho_US` is
  2 vs 1; `P_US` `(1/2,1/2)` vs conditioned `(1/3,2/3)`, while `P_UE` agrees
  `(1/2,1/2)` (`Z_UE=2/3`, `Z_US=3/4`). C13 early termination: independent
  one-shot `a,b` cost 1 and `c` cost 2, budget 2, horizon 2; feasible
  `{ab,ba}`, `Z=1/3`, conditioned `(1/2,1/2)`; raw `(1/3,1/3)`,
  `Q=2/3<1` (`c` first terminates at length 1 with mass `1/3`), constant
  `rho=2=Q/Z` not `1/Z=3`, normalized `(1/2,1/2)` matches conditioned. **C14
  restricted path6 horizon/budget 5**: action subset
  `{catalyze_3,grow_0,grow_2,nucleate_1,role_2,role_4}`, four legal goal
  words, dead-end prefixes of total mass `1/2`, `Q=Z=1/2`, budget never binds,
  `rho_UE=rho_site=rho_within=rho_US=1`; raw UE `{1/6,1/6,1/12,1/12}`,
  normalized/conditioned UE `{1/3,1/3,1/6,1/6}`, raw US
  `{1/4,1/8,1/16,1/16}`, normalized/conditioned US `{1/2,1/4,1/8,1/8}`. On a
  raw-`1/6` word `q_UE=1/6=(1/6)*1` and
  `q^norm_UE=1/3=(1/3)*1*(1/2)/(1/2)`; mixing `q_raw=P^cond*rho` would
  falsely assert `1/6=1/3`. Fixed-horizon `P_UE`/`P_US` goal/hit probabilities
  and TV are normalized by completion mass `Q`, with raw masses and `Q`
  reported separately (`P_UE_goal_raw`, `P_US_goal_raw`, `P_UE_hit_raw`,
  `P_US_hit_raw`, `completion_mass_Q_UE`, `completion_mass_Q_US`,
  `TV_raw_PUE_vs_PUH_word`, `TV_raw_PUE_vs_PUS_word`); C13 normalized goal
  `1`, normalized TV `0`, raw goal `2/3`, raw TV `1/6`. The E3
  selection-information theorem uses the normalized fixed-horizon law
  `P_UE(w)=q^norm_UE(w)`, with
  `I_UE(w)=-log2 P_UE(w)=log2(Q_UE*B^seq_UE(w))` and
  `b_min=Q_UE*min B^seq_UE(w)`, certificate `1<=p*b_min<=N_G`; path growth L6
  `1/64<=7/32<=35/64`, cycle growth L6 `1/512<=11/32<=53/128`; C13 raw
  `p*3=3>2` and C14 raw `p*6=6>4` are flagged
  `raw_prefix_product_upper_bound_holds_exact=false`. README static-footprint
  soundness is baseline-only (`0` baseline failures; priority growth-L6 `32`
  path6/`40` cycle6 failures, `16`/`16` at L5). Round3Lean's one-shot
  bit-setting model matches `e3_core` (`aa`/`bb` disabled, `r>=1`), compiles
  rc0 with standard axioms only, and the Python witness `ab`,`ba` is legal in
  all variants. E3 verified: 17 tests, check_e3 818/0, data sha `22f3ddf4…`
  (770,226 bytes), E3_README sha `e2b27436…` (80,319 bytes), e3_core sha
  `2979148b…`, run_study sha `6f21fbb8…`, check_e3 sha `ffc0eea7…`, test_e3 sha
  `e6433835…`, new `horizon_vs_feasible_mass_distinction` JSON block; E3_MANIFEST
  refreshed and matches 6/6 current artifact hashes plus historical Round2
  note hash `4e0b184d…` (manifest sha `f46dbb94…`), and the Round-2 E3 note
  remains intentionally historical (245 words; no C10-C14/four-convention
  wording). E6's README framework defines `P^raw_UE`/`P^raw_US` as raw
  branch-product weights: probability laws only on maximal terminal histories
  or fixed-length sets with no early termination; fixed-horizon early-termination
  sets are subprobability weights with completion masses `Z_UE,Z_US<=1`;
  `P_UH` normalized; `P^cond=P^raw/Z` when normalized; executable
  `raw_weight_dicts`, `law_dicts(records, normalize=False)` accepts
  subprobabilities `(0,1]` (`normalize=True` gives conditional laws),
  `normalized_law_dicts`, `fixed_horizon_law_summary`; policy evaluator
  supports early termination: `policy_histories` drops early-terminated
  branches before the horizon and records completion/early-termination
  mass/stats, with `policy_completion_mass`, and `policy_law`/
  `policy_goal_law` default to raw subprobability weights with
  `normalize=True` completion-conditioned; `W_ladder(4,2)` horizon 4
  evaluated by both uniform UE/US kernels yields two length-4 words raw `1/16`
  each, total/completion mass `1/8`, early-termination mass/deficit `7/8`
  (dropped stage0/1/2 poison masses `1/2,1/4,1/8`), `P^cond` `1/2` each, raw
  goal mass `1/16`, completion-conditioned goal probability `1/2`,
  goal-conditional mass 1 on the unique goal word, while terminal-history
  `q=1/16` and KL `log2 16` remain valid; new JSON block
  `fixed_horizon_early_termination_ladder4` with 14 tamper probes.
  E6 corrects scheduler
  ordering to `q_UH<q_US<q_UE` everywhere (`W_tri` 3/5<5/8<2/3; forcing costs
  `log2(3/2)<log2(8/5)<log2(5/3)`; `W_site` reverses 1/2>1/3=1/3) and records
  `W_flag` as five executable states (three decision states 0,1,2; terminal
  goal 3/fail 4) with the one-bit reading counting only first-event memory
  1/2: separate initial phase `(1/3)log2(32/27)`, state 1 zero, state 2
  `1/3`, total `log2(4/3)`; W_flag_build six states same KL. Other E6 results
  (W_raw 2 bits, W_depth P_UH non-consistency, token bound W_ladder, rule-
  relative W_charge 4 inc vs 1 set, W_reuse credit r, net r-1) are preserved.
  E6 verified 19 tests, check_e6 525/0 (21 floats, 14 tamper probes rejected),
  data sha `0dbbe922…`, README sha `a2c4fc0b…`, manifest 6/6
  (sha `39aa6f12…`) + historical note `c655591b…`. E7 gives exact finite
  counterexamples separating GF, event/site
  and WF fairness across linearizations (`W_GF2`: 6 linearizations, 2 GF-fair,
  4 not), resolving Round-2 T7.
- **Infinite limits must be quantified explicitly.** F5 separates linear vs
  quadratic mean-field feedback thresholds (M_Q quadratic pairing leaves
  invasion threshold `lambda=1` and can add saddle-node/bistability; M_L
  linear budding threshold
  `lambda*=(delta_A*q+beta*(delta_B-gamma))/(beta+q)`); at threshold equality
  `lambda*=0` the Jacobian has neutral eigenvalue `0` with negative trace, not
  linear instability (witness `beta=3,gamma=2,omega=0,delta_A=delta_B=1`,
  `[[-4,4],[3,-3]]`, trace `-7`, det `0`, eigenvalues `0,-7`), while strictly
  negative `lambda*` has one positive eigenvalue; all finite chains absorb
  a.s. and ODE thresholds are candidate mean-field asymptotics. F6's L0-L5
  definition texts separate event-indexed horizons `h>=1` from continuous-time
  horizons `t>0` (L1 excludes `h=0`/`t=0` as vacuous): L0 finite-N absorption;
  L1 fixed-horizon limit exists and is positive (strong form 1); L2
  growing-horizon metastability requires limit 1 and may use N-dependent
  initial laws (positive-probability diagonal `p` with `0<p<1`, or
  `limsup<=p<1`, explicitly NOT L2); L3 infinite-volume survival; L4a positive
  asymptotic marginal (`limsup_{t} P_inf(site active at t)>0` or nontrivial
  upper invariant law) and L4b pathwise local survival = arbitrarily late
  activity (`P_inf(for every finite T exists t>T with site active)=1` /
  `sup{active time}=infinity` a.s.; event-indexed analog: for every finite n
  exists m>n active at event m a.s., i.e. active at arbitrarily large event
  indices a.s.), inequivalent with neither implying the other in general and no
  unqualified L4 label; "infinitely many times" is NOT equivalent to
  "arbitrarily late times" in continuous time because the bounded interval
  `[0,D_i)` contains infinitely/uncountably many times a.s. but has finite
  supremum `D_i<infinity`; L5 iterated-limit asymmetry. F6 splits
  event-indexed survival `FT_ev` (`P(T>h)>0` for every finite event horizon)
  from holding-time positivity `FT_ct` (`P(tau>t)>0` for every finite `t`), but
  the event-indexed jump chain/T/FT_ev/E[T]/recurrence are defined only for
  finite-state finite-rate worlds with 0<q(x)<∞ (next jump exists): the
  two-state chain has `T=1` exactly (FT_ev fails) yet `tau~Exp(q_1)=Exp(1)`
  gives `P(tau>t)=e^{-t}>0` for every finite `t` (FT_ct holds). The death-only
  full-occupancy system on Z has `q(x_0)=sum_{i in Z}1=∞`, undefined `p`, no
  first event, and `T`/FT_ev/E[T] undefined (not `=1`); only continuous-time
  survival is recorded (`P(tau>t)=1` for every finite `t`, `P(tau=∞)=1`, every
  fixed site dies a.s., finite-window `P(all W inactive at ln2)=2^{-|W|}`);
  both L4a and L4b fail for this death-only witness: marginal `e^{-t}->0`
  (`1/2` at ln2), and each fixed site's active-time set is exactly the bounded
  interval `[0,D_i)` with `D_i<∞` a.s., which contains infinitely/uncountably
  many times with probability 1 (`contains_infinitely_many_times=true`,
  `P_active_at_infinitely_many_times="1"`) but has finite supremum
  (`sup_active_time_finite_a_s=true`), so `P_active_at_arbitrarily_late_times="0"`
  and `L4b_satisfied=false`; "infinitely many times" is NOT equivalent to
  "arbitrarily late times".
  The finite-capacity N-site full-occupancy family is separate: finite total
  rate N, jump chain exists, `T_N=N` deterministically (`P(T_N>h)=1` for h<N,
  0 for h>=N, `P(T_N=∞)=0`), `P(tau_N>ln2)=1-2^{-N}`, `E[tau_N]=H_N`; it
  realizes continuous-time L2->1 via the explicit rational sequence `N_m=m^2`,
  `t_m=log m` (`P(tau_{N_m}>t_m)=1-(1-1/m)^{m^2}->1` with exact bound
  `0<=(1-1/m)^{m^2}<=2^{-m}->0`), alongside deterministic `T_N=N` (so L0 holds
  and event-indexed L2 holds trivially via `h_N=N-1`); different
  model/initial law from the single-seed colony, with no event-indexed
  infinite-system limit claimed. The new rational
  `persistence_definition_witnesses` L0-L5/L4a-L4b block and
  `markov_t_N_4_pow_N_witness` in `results.json` records
  these witnesses. F6 gives L0-L5 distinctions and noncommuting
  finite/infinite limits (`2/3` vs `0` at `lambda=2`) with a repair-closed
  self-generated-neighbourhood example: maximum simultaneous occupancy `K`
  (`P(K>=m)=u_m`, `E[K]=2` at `lambda=1/2`) is distinct from ever-active
  recruited range `L` (`P(L>=m)=1,1/2,3/10,41/230,697/6670,...`, first-five
  sum `302/145>2`, certified `E[L] in [2.21968,2.22652]` via exact enumeration
  through `m=12` plus proved supermartingale tail certificate and independent
  ordered-state checker), with general initial-occupancy formulas for
  `lambda<1`: `E_k[tau]=(k+1)/(2(1-lambda))`,
  `E_k[events]=[k(1+lambda)+2lambda]/(1-lambda)`; at `lambda=1/2`, initial
  occupancy `k=2` gives `E_tau=3` and `E_events=8` (not infinity). Strict
  single-seed L2 refutation in both forms at `lambda=2` (first-event death `1/5` for
  every `N>1`, `P_N(T>h)<=4/5`); coupling uses `N-1` recruitments with Poisson
  tail `P(Poisson(2*lambda*t)>=N-1)->0`, giving
  `limsup_N P_N(tau_N>t_N)<=2/3<1` (upper bound only, NOT convergence to 2/3;
  `t_N=4^N` gives exact Markov `P_N(tau_N>4^N)<=(2^N-1)/4^N->0`, rational
  witness `N=1..8`, strictly decreasing `<=2^{-N}`), while positive-probability
  diagonal survival (limit 2/3; existence-only for a specially chosen diagonal
  sequence, not universal convergence and explicitly NOT L2), fixed-horizon
  positive limits, conditioning and noncommuting
  limits remain; two-state jump returns are exactly `2` events vs continuous
  `1/(pi_i q_i)=(1+epsilon)/epsilon`. F6 verified 20 tests, check_f6 831/0,
  27 tamper probes; results sha `888e7065…`; note sha `8ebbf6b6…`; f6_core sha
  `5bf40ac5…`; f6_study sha `ce871d64…`; check_f6 sha `c5ce5829…`; test_f6 sha
  `fe285f67…`. F7 maps finite
  topology/quenched-disorder boundaries.
- **Independent foundations exist but remain exploratory.** H3 (RCR) and H4
  (TSF) give exact finite formulations (609 and 648 checks) with no priority
  or physical claim.
- **No positive rootless autonomous cumulative organization yet.** Round 3
  remains boundary/calibration plus definitional advances; the central
  question is open.

## Surprises

- Spectral convexity brackets (`minE <= 1/alpha <= maxE`) are often mistaken
  for sharp lifetime laws; finite absorption invalidates persistence readings.
- The Round-2 C4 dynamic target is out-of-sample rare, and simple surface
  features nearly determine C2 outcomes—both strongly constrain earlier
  narratives.
- Writable damage can make causal geometry operationally idle on canonical
  spanning trees, but not universally: same construction cost and register
  count can yield 0 vs 1 repair after the same edge break, and additional
  registers (larger `M`) lower rather than raise tolerable decay in the
  maintenance chain (threshold root of `(M-1)p+p^{M-1}=1` decreases with `M`;
  at `p=1/16`, `D(14)>0` at `M=15` vs `D(19)<0` at `M=20`). Effective
  propagation distance is measured from the current live source set
  `L(s)` (`D_prop=min_{u in L(s)}d_H(u,v)`); source-specific equality needs a
  nearest live source and executable equality additionally no install shortcut
  (complete5 `P_5`: unique-live-source graph/prop-only 4 vs constructive 2;
  live sites `{0,3}` graph 4 vs prop-only/constructive 1 via `prop:9:4`), and
  `n+e` is exact restoration while predicate recovery is `2n-1` (five-cycle
  10 vs 9; spanning tree 9 vs 9).
- Star initial-law behaviour is seed-location sensitive: a hub seed has
  first-event extinction `1/(N+1)` and conditional leaf formation makes
  macroscopic initialization unnecessary for high-probability survival; only
  the leaf seed has fixed `1/2` early extinction at unit rates.
- The D6 `MD`/`SED` separation runs opposite to a simple "damaged value causes
  collapse" reading: damaged value 2 enables the separation, while raw reset
  `1->0` with shared events collapses it (`SED=MD` 90/90).
- Same costed world can be observer-identical while differing in maintenance
  cost; handled/potential/realized/effective geometry must be kept separate.
- Adding a feasible-slice resource budget leaves `P_UH`/`P_UC` equal to the
  conditioned unrestricted laws but not `P_UE`/`P_US` in general: four
  conventions `P^raw_L` (mass `Z_L=sum_{w in H_L^R} P^raw_L(w)`),
  `P^cond_L=P^raw_L/Z_L`, raw sequential
  `q_L` (completion mass `Q_L`), normalized `q^norm_L=q_L/Q_L`; `Z_L` is the
  raw unrestricted feasible-slice mass (probability unrestricted local law
  produces length-L word in H_L^R: reaches horizon L AND stays within budget
  at every prefix), NOT bare horizon completion and NOT merely "no branch
  stops before L"; `Q_L` is budgeted sequential completion mass under
  budgeted local selection (different law/event; Z_L and Q_L differ: C10 base
  horizon 1 both UE/US, Z=5/6,Q=1; C11 1 vs Z=1/2,Q=1; C12 1 vs
  Z_UE=2/3,Z_US=3/4,Q=1; C13 1 vs Z=1/3,Q=2/3; C14 dead-end control base
  horizon=Z=Q=1/2 budget non-binding; new
  `horizon_vs_feasible_mass_distinction` JSON block); `q_UE=P^raw_UE*rho_UE`,
  `q_US=P^raw_US*rho_US`, `q^norm_L=P^cond_L*rho_L*(Z_L/Q_L)`; local clocks
  implement only raw sequential selection up to horizon/early termination,
  while conditioning on `Q_L` or `Z_L` is global post-selection. C10 (`1/6`
  vs `1/5`), C11 (`1/2` vs `1/2`), C12 site branching (`P_US 1/2,1/2` vs
  conditioned `1/3,2/3`, `P_UE` agrees), C13 early termination (`Q=2/3<1`,
  raw `1/3,1/3` vs conditioned `1/2,1/2`, normalized agrees), and C14
  restricted path6 horizon/budget 5 (`Q=Z=1/2`, dead-end mass `1/2`,
  `rho=1`, raw UE `1/6` vs normalized/conditioned `1/3`; mixed
  `q_raw=P^cond*rho` would assert `1/6=1/3`) are all exact. Fixed-horizon
  `P_UE`/`P_US` goal/hit/TV are normalized by completion mass `Q` with raw
  masses and `Q` reported separately. Normalized selection certificate
  `1<=p*b_min<=N_G` with `b_min=Q_UE*min B_UE` gives C13 `p=1,b_min=2,N_G=2`
  and C14 `p=1,b_min=3,N_G=4`; raw prefix diagnostics `p*3=3>2` (C13) and
  `p*6=6>4` (C14) are flagged
  `raw_prefix_product_upper_bound_holds_exact=false`. Static-footprint
  soundness is baseline-only (priority growth-L6 `32` path6/`40` cycle6
  failures).
- Same maximum simultaneous occupancy `E[K]=2` at `lambda=1/2` does not bound
  the ever-active recruited range: the interval can shift and recruit new
  sites, giving `P(L>=3)=3/10` (not `1/4`) and `E[L] in [2.21968,2.22652]`.
- Event-indexed survival and holding-time survival are distinct: a two-state
  chain killed after one jump has `P(T>h)=0` for every `h>=1` (FT_ev fails)
  yet `P(tau>t)=e^{-t}>0` for every finite `t` (FT_ct holds); general
  initial occupancy at `lambda<1` gives `E_2[tau]=3`, `E_2[events]=8` at
  `lambda=1/2` (not infinity). Event-indexed objects are defined only for
  finite total exit rate `0<q(x)<∞`: death-only full occupancy on Z has
  `q=∞`, undefined `p`, no first event and undefined `T`/FT_ev (continuous-
  time `P(tau>t)=1`, `P(tau=∞)=1` only), while the finite-capacity N-site
  family is separate (`T_N=N`, `P(tau_N>ln2)=1-2^{-N}`, `E[tau_N]=H_N`, and
  realizes continuous-time L2->1 via `N_m=m^2`, `t_m=log m`,
  `P=1-(1-1/m)^{m^2}->1` with exact bound `<=2^{-m}`). L2 requires limit 1
  and may use N-dependent initial laws; a positive-probability diagonal
  limit `p<1` is explicitly NOT L2 (single-seed interval colony at
  `lambda=2` fails L2: first-event death `1/5`, `limsup<=2/3` is an upper
  bound only, not convergence, with `t_N=4^N` giving `(2^N-1)/4^N->0`; the
  diagonal 2/3 is existence-only for a specially chosen sequence). L4a positive
  asymptotic marginal and L4b pathwise local survival = arbitrarily late
  activity are inequivalent and both fail for death-only full occupancy
  (marginal `e^{-t}->0`, `1/2` at ln2; active-time set `[0,D_i)` contains
  infinitely/uncountably many times with probability 1 but finite supremum
  `D_i<∞` a.s., so `P_active_at_arbitrarily_late_times="0"` and
  `L4b_satisfied=false`; `contains_infinitely_many_times=true`,
  `P_active_at_infinitely_many_times="1"`, `sup_active_time_finite_a_s=true`;
  "infinitely many times" NOT equivalent to "arbitrarily late times";
  no unqualified L4 label).
- Raw E6 branch-product weights are not automatically probability laws: on a
  fixed-horizon early-termination set `P^raw_UE`/`P^raw_US` are subprobabilities
  with completion masses `Z_UE,Z_US<=1`, while `P_UH` is normalized and
  `P^cond=P^raw/Z`; the policy evaluator supports early termination
  (`policy_histories` drops early-terminated branches and records completion/
  early-termination mass/stats, `policy_completion_mass`, `policy_law`/
  `policy_goal_law` raw defaults with `normalize=True` completion-conditioned);
  `W_ladder(4,2)` horizon 4 evaluated by both uniform UE/US kernels yields two
  length-4 words raw `1/16` each, total/completion mass `1/8`,
  early-termination mass/deficit `7/8` (dropped stage0/1/2 poisons
  `1/2,1/4,1/8`), `P^cond` `1/2` each, raw goal mass `1/16`,
  completion-conditioned goal probability `1/2`, goal-conditional mass 1, and
  terminal-history `q=1/16`, KL `log2 16` remain valid.
- A zero threshold `lambda*=0` is not automatically linear instability: at
  threshold equality the empty-state Jacobian has eigenvalues `0` and `-7`
  (trace `-7`, det `0`), so linearization is neutral and nonlinear analysis is
  required; only strictly negative `lambda*` gives a positive eigenvalue at
  zero baseline infection.
- The Moore bound is a degree/diameter constraint `n<=M_{Delta,D}`, not a
  blanket exclusion of diameter 2 for bounded degree: `wagner_M8` (max degree
  3) realizes diameter 2 at all 12 registers (M=20), since `M_{3,2}=10>=8`
  permits it; the complete8 `M=36` capacity formula uses `35p+p^{35}<1`
  (`(M-1)p+p^{M-1}` with `M=36`).

## Open questions / Round-4 priorities

1. Build one genuinely positive rootless costed self-built-link
   self-maintaining world with stochastic damage/repair, matched geometric and
   low-diameter fabrics, and prevented/removed controls.
2. Complete interrupted lanes: A3, E1, F4, G5, C5, B5, B7, D5, E5, G6
   note/verifier, G2 note, D7 verifier/README.
3. Prove transfer/limit-order theorems and pair each load-bearing Lean theorem
   with an explicit operational Python correspondence.
4. Re-observe C1/C4 blinded outcomes with preregistered multiplicity and
   finish representation-invariant blind-pair tests.
