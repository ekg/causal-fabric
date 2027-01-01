# Round 3 synthesis — Extinction, self-maintained geometry, and broader discovery

*Governing vision: `DIRECTION.md`. Operator acceptance/redirection:
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`;
Round-2/3 orientations. Additive synthesis; no physical/quantum/gravity claims.*

## Central question

Under what conditions can an organization maintain and develop the causal
fabric necessary for its own continued existence? Round 3 completed several
interrupted Round-2 lanes and opened parallel alternative approaches.
Verification snapshot: `VERIFICATION_ROUND3.md` (2027-01-01 preserved report;
latest in-file snapshot 21:05 UTC supersedes earlier in-file counts; HEAD
`21164af3` plus the 16 uncommitted E6/F6/B6 correction files; only these eight
summary documents modified by this sync). Latest corrected lane reruns: E3
(Round-2) 17 tests passed (`check_e3` 818/0; data sha `22f3ddf4…`, 770,226
bytes; E3_README sha `e2b27436…`, 80,319 bytes; e3_core `2979148b…`; run_study
`6f21fbb8…`; check_e3 `ffc0eea7…`; test_e3 `e6433835…`; new
`horizon_vs_feasible_mass_distinction` JSON block; E3_MANIFEST refreshed,
matches 6/6 current artifact hashes + historical Round2 note hash `4e0b184d…`,
manifest sha `f46dbb94…`), E6 19 tests passed (`check_e6` 525 checks/0
failures, 21 display floats, 14 tamper probes rejected; data sha `0dbbe922…`;
E6_README sha `a2c4fc0b…`; manifest sha `39aa6f12…`, 6/6 hashes + historical note
`c655591b…`), F6 20 tests passed (`check_f6` 831/0, 27 tamper probes; results sha
`888e7065…`; note sha `8ebbf6b6…`; new rational `persistence_definition_witnesses`
L0-L5/L4a-L4b block plus `markov_t_N_4_pow_N_witness`; f6_core `5bf40ac5…`;
f6_study `ce871d64…`; check_f6 `c5ce5829…`; test_f6 `fe285f67…`). Other lanes last
recorded: B4 15 tests passed (`b4_verify` 1715 checks/0 errors; current
explicit-history-phase worktree results sha `325e6fd2…`; committed correction
baseline `1ae988a5…`), A6 15 tests passed (`verify.py` PASS 24 check groups;
data sha `8bfafeca…`; note sha `d14c7dc6…`; README sha `71ce6e3c…`), B6 17
tests passed (`verify_b6` 332/332 checks, 35/35 tamper probes; results sha
`bf0cd873…`; verification sha `f111d345…`; note sha `a97546a1…`; README sha
`24deaf73…`; test_b6 `f6b7079f…`; verify_b6 `f7e09124…`), B1 12 tests passed (`b1_verify` 693/0 checks, 12/12 probes;
results sha `0031c65d…`), F5 13 tests passed (`check_f5` 70/0; f5_results sha
`97066352…`; F5_README sha `8c08fcd8…`).
`Round2Central`, `LaneCExtinction`, `Round3Lean` compile rc0 with standard
axioms only (Round3Lean sha `e038e79a…`); its one-shot bit-setting model
matches `e3_core` (`aa`/`bb` disabled, `r>=1`), and the Python witness
`ab`,`ba` is legal in all variants. Adversarial synthesis:
`ADVERSARIAL_REVIEW_ROUND3.md`.

## What was established (scoped)

- **Extinction/QSD/spectral (A5, A7; A6).** Finite-state transient-block
  identities (survival `S_n=mu Q^n 1`, moments, rational generating function),
  Collatz–Wielandt/row-defect bounds, QSD theory, exact/Sturm-certified QSD
  quantities for 72 small models, and an exact damage/renewal lifetime
  trichotomy in `gamma=alpha-beta`: bounded for gamma<0, superexponential for
  gamma>0, and at gamma=0 bounded for `lambda<1`, polynomial/log/bounded at
  `lambda=1`, exponential for `lambda>1`. At `gamma=0` the exact mean carries
  the `1/lambda` factor: `E1(n)=(1/delta) sum_{j=1}^n lambda^{j-1}/j^alpha ->
  Li_alpha(lambda)/(delta lambda)` for `lambda<1`; at
  `alpha=beta=0,delta=1,lambda=1/2` this gives `2(1-2^{-n})->2`, not `1`.
  Critical transfer is restricted to full-occupancy boxes; a single finite
  seed at `lambda=lambda_c(Z^d)` dies a.s. for all `d>=1` (path/ring `d=1`
  specialization `lambda_c(Z)=lambda_c(Z^1)`), and critical complete-graph
  scaling is single-seed `~(1/2)log n` versus full-occupancy `Theta(sqrt n)`.
  Infinite volume boundaries: full-occupancy `Z^d` has `P^V(tau=inf)=1` for
  every `lambda>=0`, with fixed-site infection probability tending to 0 for
  `lambda<=lambda_c(Z^d)`, while for `lambda>lambda_c(Z^d)` the full-occupancy
  law converges to a nontrivial stationary distribution with positive
  fixed-site density (not necessarily full occupancy). Matched-budget degree
  accounting is preserved: `B=2*beta*|E|/n=beta*average_degree` matches average
  per-node capacity/uniform-seed initial activation rate, not average degree or
  degree distribution (n=8: ring `C_8` avg degree `2`, `beta=B/2`; star `S_7`
  avg degree `7/4`, `beta=4B/7`, ratio `8/7`; path `P_8` matches star in avg
  degree `7/4` and `beta=4B/7` but not degree distribution/diameter).
  Path/ring matched thresholds are `b_c=2*lambda_c(Z)` (`d=1`); ring
  `beta=b/2` is size-independent; path `beta_n=b*n/(2(n-1))` is
  size-dependent, with finite-n critical budget `2*lambda_c(n-1)/n<b_c` and
  only the monotone full-occupancy lower bound transferring. The `K_n` caution is preserved:
  finite-`n` statements only, no locally finite infinite `K_n` limit, and the
  mean-field ODE/density is a moment closure, not a probability measure. On
  the star, initial law is seed-location dependent: a single hub seed `(1,0)`
  has first-event extinction `1/(N+1)` at unit rates (`1/(1+lambda*N)`
  general), whereas a leaf seed `(0,1)` has `1/2` (`1/(1+lambda)` general),
  independent of `N`. Conditional on hub survival over any fixed positive
  interval `[0,t]`, leaves are independent two-state chains and
  `L_t ~ Bin(N,p_t)` with `p_t=(beta/(beta+delta))(1-e^{-(beta+delta)t})>0`,
  so a macroscopic leaf fraction forms w.h.p. (law of large numbers/Chernoff);
  the earlier claim that macroscopic initialization is necessary for
  hub-seed high-probability exponential survival is withdrawn. For a leaf seed
  the fixed positive early-extinction probability `1/(1+lambda)` precludes an
  unconditional `P_n(tau>e^{bn})->1` (Jo's Theorem 2.1 is stated for
  macroscopic leaf occupancy). The exact star single-seed bridge bound is
  preserved: `N=32,lambda=1,K=16` probability
  `9502720/27544209 < 25/68 < e^{-1}`. Finite `rho<1` still absorbs; brackets
  `minE <= 1/alpha <= maxE` are convexity bounds, not sharp lifetime laws.
  CTMC and UES event measures differ and must be declared.
- **Endogenous geometry (B1, B4, B6).** Exact costed register accounting
  (formation `2(n-1)`; exact-restoration maintenance `n+e`; predicate recovery
  lower bound `2n-1`), register frontiers, writable-vs-blocked damage
  distinctions, observer-identical/different-maintenance-cost worlds, and B6's
  maintenance-capacity bound. B1's n=4 matched-cost comparison distinguishes
  **allowed links** (potential pairs) from **active links** (realized
  registers): exhaustive 64-subset enumeration gives four labeled
  vertex-transitive allowed-link sets that reach `O_common` (three labeled
  4-cycles with 4 allowed links and `K4` with 6; two isomorphism classes), so
  the rootless fixed allowed-link minimum is **4** while the rootless active
  minimum is **3**. Under active-link cap 3, rootless fixed
  `F_K4_common_cap3` (all 6 pairs allowed, <=3 active) reaches `O_common` at
  cost **16** identically to `A_cap3` (16/34/43/17 across high_nucleation/
  high_formation/high_communication/balanced), whereas `F_C4_cap3`,
  `F_K4_strict_cap3` and cap<=2 fail; the sharp restriction is an allowed-link
  budget <=3 or the strict fixed-intact predicate. CE2 is corrected:
  `F_star0::star3` ties `A::star3` in accessibility (16) and star repair
  profile (min 2, avg 5/2, max 4) but **not** in lifetime (295.0425 vs
  2307.2046 expected events under high_nucleation); only accessibility/repair
  tie. B4 carries an explicit
  `first_distinction_available` history phase (`initial_empty_history` vs
  `post_first_event`): `seed_i` is enabled only on the empty history at the
  initial all-zero state; after any event, including extinction back to
  all-zero, every seed is disabled; resuming a replay from any supplied state
  (including an extinct all-zero state) starts `post_first_event` and cannot
  restore seed permission. The auditor word `seed_0, form_01, decay_node_0,
  seed_1, conduct_1_to_0, renew_01` is rejected at its fourth event
  (zero-indexed step 3, `seed_1`) on all four topologies. Conduct-only
  accessibility and the full six-kind alphabet are preserved (intact pair
  reports zero enabled conducts, `operational_accessibility` 0, not graph
  distance 1; prevented/removed controls evaluate the same full alphabet).
  B6 observer-world propagation requires an active link register and a live
  enabler, and installation requires a live endpoint; the direct all-live state
  is unreachable (`maintenance_writes_per_cycle_all_live=null`), while relay
  all-live is reachable (5 live bits, 5 writes). Computed raw-transition
  interleaved reset-cycle costs are 3 vs 5 writes for maximal reachable live
  support 3 vs 5 bits. The full-reset identity `n+e` explicitly assumes
  interleaved one-bit-at-a-time resets and is an **exact-restoration**
  identity; a simultaneous reset of all live bits leaves no live enabler and
  is absorbing. Recovery to the organization predicate `O` instead has lower
  bound `n+(n-1)=2n-1` regardless of `e>=n-1`: on the five-site cycle
  (`n=e=5`, ten initially live bits) exact Dijkstra gives 10 writes for exact
  restoration but 9 for `O` recovery (5 signal propagations + 4 register
  reinstalls); for a spanning tree (`e=n-1`) the two coincide at 9 vs 9.
  Effective propagation distance is measured from the current live source set
  `L(s)`: with registers frozen `D_prop(s,v)=min_{u in L(s)} d_H(u,v)`, and
  `D_cons(s,v)<=D_prop(s,v)<=d_H(u0,v)` for every `u0 in L(s)`. Source-specific
  equality `D_prop(s,v)=d_H(u0,v)` requires `u0` to be a nearest live source
  (e.g. `L(s)={u0}`); executable equality `D_cons(s,v)=d_H(u0,v)` additionally
  requires no install shortcut (sufficient: frozen registers/prop-only
  alphabet). On a reachable damaged complete5 realization (`H(s)=P_5`, sites
  1-4 dead, only site 0 live), `d_H(0,4)=4`, prop-only 4, constructive **2**
  via `install:3, prop:3:4`; on the same path with live sites `{0,3}`,
  `d_H(0,4)=4` but `d_H(3,4)=1` and `prop:9:4` makes site 4 live in one step,
  so prop-only and constructive distance are both **1**; frozen registers
  alone are insufficient. The diameter/register frontier and Hamiltonian-path
  diameters are frozen-register realized-subgraph diameters. Moore scope: the
  Moore bound constrains `(n,Delta,D)` by `n<=M_{Delta,D}`; at n=8,
  `Delta=3` it permits `D=2` (`M_{3,2}=10`) and excludes only `D=1`
  (`M_{3,1}=4<8`), so it is not a blanket exclusion of diameter 2 for bounded
  degree: `wagner_M8` has max degree 3 and supplied diameter 2 and realizes
  diameter 2 at all 12 registers (`M=20`), while path8/cycle8/grid2x4/cube_Q3
  cannot reach diameter 2 by subgraph monotonicity (supplied diam 7,4,4,3).
  Vertex-connectivity register-price qualification (correction record item 10):
  the degree-sum price `ceil((k+1)n/2)` applies only for `k>=1` (`κ>=2`); for
  `k=0` (`κ>=1`, plain connectivity) the exact minimum is `n−1` (a spanning
  tree), not `ceil(n/2)`: complete8 connectivity price is 7 not 4, and
  K5/K6/K8 `κ=1` minima are 4/5/7. The exact register-price table adds a
  `κ>=1` column (n=8 all 7, n=6 all 5); `complete_graph_witnesses` cover only
  `κ=2,3`; the Harary caveat is range `2<=κ<n`, not `κ=1`. Added verifier
  checks `kappa1_spanning_tree:complete8`, `kappa1_spanning_tree:cycle8`,
  `kappa23_complete8_values`, `complete_kappa1_n_minus_1`,
  `complete_witnesses_scope_kappa_ge_2`, tamper probes `kappa=1 complete8
  price 7->4` and `kappa=1 cycle8 price 7->4`, and test
  `test_kappa1_connectivity_price_is_n_minus_1`.
  Capacity direction is corrected: additional realized registers (larger `M`)
  lower the tolerable decay probability `p` (threshold root of
  `(M-1)p+p^{M-1}=1` decreases with `M`); at `p=1/16` (`k_cap=15`),
  penultimate `k=14` at `M=15` has `D(14)>0` while `k=19` at `M=20` has
  `D(19)<0`. Geometry is not universally idle under writable damage: on complete5
  two reachable five-register goal states, both constructed in 9 events,
  require 0 vs 1 repair events after breaking edge (3,4) (non-bridge vs
  bridge). Executable propagation distance is computed by exact 0-1 BFS over
  link-install and propagation events: direct 1, relay 2; a dead supplied link
  changes potential hop 2->1 while executable propagation stays 2. The
  hardcoded 4-vs-5 all-live claim is removed from the B6 README. Capacity
  formulas: for non-full states `1<=k<=M-1`, interior `D(k)=1-pk-p^k` for
  `1<=k<M`; all non-full states have positive drift iff
  `(M-1)p+p^{M-1}<1` (approximately `p<1/(M-1)`); full occupancy always has
  `D(M)=1-pM-p^M-(1-p)^M <= -p^M < 0`, with differences
  `D(k)-D(k+1)=p-p^k(1-p)` for `k<=M-2` and
  `p-p^{M-1}(1-p)+(1-p)^M` at `k=M-1`. Correction record item 9 fixes the
  complete8 diameter-1 `M=36` capacity formula to `35p+p^{35}<1` (theorem
  `(M-1)p+p^{M-1}<1`); the `M=15/16/20/36` formulas
  `14p+p^{14}`, `15p+p^{15}`, `19p+p^{19}`, `35p+p^{35}` are verified, and
  `results.json` is unchanged. "Self-built" connectivity still
  activates registers on a supplied potential edge set in the current model.
- **Blinded discovery (C6, C7).** Out-of-sample n=7/8 audits: C4's dynamic
  target is a minority phenomenon (`320/5760` worlds; `P_DYNAMIC_CORE=0/5936`);
  odd-cycle splits complicate geometric interpretation; measurement definitions
  disagree strongly. On C2's 180 worlds, an 18-surface-feature 1-NN reaches
  129/132/132/129, refuting the strong surface-feature impossibility claim;
  provenance leaks and 10 duplicate train/query tables were found; C1/C4 were
  not re-observed. Negative results retained.
- **Necessity/ablation (D6, D7 partial).** Maintenance/self-enabling depth
  separation, source-SCC theorem, and nine tautology-free necessity criteria
  exposing fake cores/predicate encoding. The `MD`/`SED` separation is enabled
  by the declared damaged value `2` (distinct generation `0->1` and repair
  `2->1` rules); under raw reset `1->0` with shared events, single-input-guard
  MGR gives `SED=MD` in all 90 checked worlds (`n=2,3,4`), while multi-guard
  AND-seeding fails in `9/64` worlds (`n=3`) and `1080/4096` (`n=4`).
- **Scheduler information/causal histories (E3, E6, E7).** Round-2 E3 corrected
  its additive-resource theorem: order-independent additive accounting preserves
  feasibility, combined-cost operational diamonds (`c(a)+c(b)<=r`), endpoints,
  remaining budget and causal classes/trace partition on the feasible slice.
  Fixed-horizon `P_UH` and `P_UC` equal the unrestricted laws conditioned on
  the feasible slice; `P_UE`/`P_US` do not in general because sequential
  resource-feasible selection re-normalises over currently affordable enabled
  events/sites. Four fixed-horizon objects are distinguished: raw unrestricted
  weights `P^raw_L` (mass `Z_L=sum_{w in H_L^R} P^raw_L(w)`), normalized
  conditional `P^cond_L=P^raw_L/Z_L`, raw sequential budgeted weights `q_L`
  (completion mass `Q_L=sum_{w in H_L^R} q_L(w)<=1`), and normalized sequential
  `q^norm_L=q_L/Q_L`. `Z_L` is the **raw unrestricted feasible-slice mass**:
  the probability the unrestricted local law produces a length-`L` word in the
  feasible slice `H_L^R`, i.e. reaches horizon `L` **and** stays within the
  resource budget at every prefix; it is **not** the bare horizon-completion
  mass and **not** merely "no branch stops before `L`" (`Z_L=1` iff every
  unrestricted branch reaches horizon `L` and stays resource-feasible through
  `L`). `Q_L` is the **budgeted sequential completion mass** under budgeted
  local selection; the two are different laws and different events and need
  not agree. Exact horizon-versus-feasible-mass witnesses: C10 base horizon
  mass `1` (both UE/US), `Z=5/6`, `Q=1`; C11 `1` vs `Z=1/2`, `Q=1`; C12 `1`
  vs `Z_UE=2/3`, `Z_US=3/4`, `Q=1`; C13 `1` vs `Z=1/3`, `Q=2/3`; C14 dead-end
  control base horizon=`Z=Q=1/2` (budget non-binding). With `rho_UE=prod_t |E_t|/|A_t|`, `rho_site=prod_t |S_t|/|S_A,t|`,
  `rho_within=prod_t |E_{e_t,t}|/|A_{e_t,t}|`, `rho_US=rho_site*rho_within`,
  the exact identities are `q_UE=P^raw_UE*rho_UE`, `q_US=P^raw_US*rho_US` and
  `q^norm_L=P^cond_L*rho_L*(Z_L/Q_L)`; raw sequential equals conditioned iff
  `rho_L=1/Z_L` identically (hence `Q_L=1`), normalized sequential equals
  conditioned iff `rho_L` is constant (value `Q_L/Z_L`). Conditions separate
  for `L=UE` and `L=US`; constant `rho_UE` or `rho_site` does not imply
  constant `rho_US` because `rho_within` is site-dependent. Local event/site
  clocks implement only raw sequential selection up to stopping at the horizon
  or early termination; conditioning on completion `Q_L` or unrestricted mass
  `Z_L` requires global post-selection/renormalization (`P_UH`/`P_UC` likewise
  require global counting). **C10 (1/6 vs 1/5)**: independent one-shot events
  costs `1,1,2,2`, budget `3`, horizon `2` give budgeted `P_UE=P_US=1/6` vs
  conditioned `1/5` (`P_UH=P_UC=1/5`), `Q=1`, `Z=5/6`, nonconstant `rho`
  (`1` vs `3/2`). **C11 (1/2 vs 1/2)**: roots `a,b` (`a:0->1`, `b:0->2`),
  continuations `c,d` both enabled after either root, costs `1,1,1,2`, budget
  `2`, horizon `2`; affordability removes `d` from each branch, yet `Q=1`,
  `Z=1/2`, `rho_UE=rho_US=2` constant (`rho_site=2`, `rho_within=1`), both
  laws assign `1/2` to `ac,bc` (`TV=0`). **C12 site branching**: site 0 events
  `a` (cost 1), `b` (cost 2) mutually exclusive and site 1 event `c` (cost 1),
  budget `1`, horizon `1`; `Q=1`, `rho_UE=3/2` and `rho_site=1` constant, but
  `rho_within` is `2` on `a` and `1` on `c`, so `rho_US` is `2` vs `1`;
  budgeted `P_US` gives `(1/2,1/2)` on `{a,c}` vs conditioned `(1/3,2/3)`,
  while `P_UE` agrees at `(1/2,1/2)` (`Z_UE=2/3`, `Z_US=3/4`). **C13 early
  termination**: independent one-shot `a,b` cost 1 and `c` cost 2, budget `2`,
  horizon `2`; feasible `{ab,ba}`, `Z=1/3`, conditioned `(1/2,1/2)`; budgeted
  raw weights `(1/3,1/3)`, `Q=2/3<1` (`c` first terminates at length 1 with
  mass `1/3`), `rho_UE=rho_site=rho_US=2` constant (`rho_within=1`), equal to
  `Q/Z=2` not `1/Z=3`; raw weights differ from conditioned while normalized
  `q/Q=(1/2,1/2)` matches conditioned. **C14 restricted path6 horizon/budget
  5**: action subset `{catalyze_3,grow_0,grow_2,nucleate_1,role_2,role_4}`,
  four legal goal words, dead-end prefixes of total mass `1/2`, `Q_UE=Q_US=
  Z_UE=Z_US=1/2`, budget never binds, `rho_UE=rho_site=rho_within=rho_US=1`;
  raw UE weights `{1/6,1/6,1/12,1/12}`, normalized/conditioned UE
  `{1/3,1/3,1/6,1/6}`, raw US `{1/4,1/8,1/16,1/16}`, normalized/conditioned US
  `{1/2,1/4,1/8,1/8}`. On a raw-`1/6` word `q_UE=1/6=(1/6)*1` and
  `q^norm_UE=1/3=(1/3)*1*(1/2)/(1/2)`; mixing `q_raw=P^cond*rho` would falsely
  assert `1/6=1/3`. The compact `horizon_vs_feasible_mass_distinction` JSON
  block records the executable C10-C14 horizon/Z/Q witnesses. Fixed-horizon
  `P_UE`/`P_US` goal/hit probabilities and TV
  are normalized by completion mass `Q`, with raw masses and `Q` reported
  separately (`P_UE_goal_raw`, `P_US_goal_raw`, `P_UE_hit_raw`,
  `P_US_hit_raw`, `completion_mass_Q_UE`, `completion_mass_Q_US`,
  `TV_raw_PUE_vs_PUH_word`, `TV_raw_PUE_vs_PUS_word`); C13 has normalized goal
  `1` and TV `0`, raw goal `2/3` and raw TV `1/6` retained. The normalized
  selection-information theorem uses `P_UE(w)=q^norm_UE(w)` (reported as
  `P_UE`), `I_UE(w)=-log2 P_UE(w)=log2(Q_UE*B^seq_UE(w))`,
  `b_min=Q_UE*min B^seq_UE(w)` and `1<=p*b_min<=N_G`; path growth L6 reads
  `1/64<=7/32<=35/64`, cycle growth L6 `1/512<=11/32<=53/128`, C13
  normalized `p=1,b_min=2,N_G=2` with raw `p*3=3>2` flagged
  `raw_prefix_product_upper_bound_holds_exact=false`, and C14 `p=1,b_min=3,
  N_G=4,N_eff=3` with raw `p*6=6>4` also flagged false. README static-footprint
  soundness is baseline-only: `0` failures in tested baseline scenarios, but
  priority growth-L6 has `32` (path6) and `40` (cycle6) static-footprint
  independence failures (`16`/`16` at L5). Round3Lean's one-shot bit-setting
  model matches `e3_core` (`aa`/`bb` disabled, `r>=1`), compiles rc0 with
  standard axioms only, and the Python witness `ab`,`ba` is legal in all
  variants. E3 verified 17 tests, `check_e3` 818/0, data sha `22f3ddf4…`
  (770,226 bytes), E3_README sha `e2b27436…` (80,319 bytes), e3_core sha
  `2979148b…`, run_study sha `6f21fbb8…`, check_e3 sha `ffc0eea7…`, test_e3 sha
  `e6433835…`; `E3_MANIFEST.json` refreshed and matches 6/6 current artifact
  hashes plus historical Round2 note hash `4e0b184d…` (manifest sha
  `f46dbb94…`). The Round-2 E3 note remains the earlier historical short
  summary (sha `4e0b184d…`, 245 words; no C10-C14/four-convention wording).
  E6's README framework now defines `P^raw_UE`/`P^raw_US` as raw branch-product
  weights: probability laws only on maximal terminal histories or fixed-length
  sets with no early termination; fixed-horizon early-termination sets are
  subprobability weights with completion masses `Z_UE,Z_US<=1`; `P_UH` is
  normalized and `P^cond=P^raw/Z` when normalized. Executable
  `raw_weight_dicts`, `law_dicts(records, normalize=False)` (accepts
  subprobabilities `(0,1]`; `normalize=True` gives conditional laws),
  `normalized_law_dicts`, and `fixed_horizon_law_summary`; the policy evaluator
  now supports early termination: `policy_histories` drops early-terminated
  branches before the horizon and records completion/early-termination
  mass/stats, with `policy_completion_mass`, and `policy_law`/
  `policy_goal_law` default to raw subprobability weights with
  `normalize=True` giving completion-conditioned laws. `W_ladder(4,2)`
  horizon 4 evaluated by both uniform UE/US kernels yields exactly two
  length-4 words (all-good goal plus last-stage poison), raw each `1/16`,
  total/completion mass `1/8`, early-termination mass/deficit `7/8` (dropped
  stage0/1/2 poison branches masses `1/2,1/4,1/8`), normalized `P^cond` each
  `1/2`, raw goal mass `1/16`, completion-conditioned goal probability `1/2`,
  and goal-conditional mass `1` on the unique goal word; the terminal-history
  calculation `q=1/16` and KL `log2 16` remains valid. New JSON block
  `fixed_horizon_early_termination_ladder4`; 14 tamper probes. E6 gives
  UE/US/UH separations with corrected ordering `q_UH < q_US < q_UE`
  everywhere (`W_tri`: `q_UH=3/5 < q_US=5/8 < q_UE=2/3`; forcing costs
  `log2(3/2) (UE) < log2(8/5) (US) < log2(5/3) (UH)`; `W_site` reverses to
  `q_US=1/2 > q_UE=q_UH=1/3`, so no universal site/event ordering),
  selection-attribution and state-feedback bounds, and unbounded reuse credit.
  `W_flag` has five executable states (three decision: initial `0`, first-event
  memory `1/2`; two terminal: goal `3`, fail `4`); the one-bit reading counts
  only the first-event memory distinction between states `1` and `2`, the
  separate initial decision phase `0` contributes `(1/3)log2(32/27)` bits,
  state `1` contributes `0`, and state `2` contributes `1/3` bit, totalling
  `log2(4/3)`. E6 verified 19 tests, `check_e6` 525 checks/0 failures (21
  floats, 14 tamper probes rejected); data sha `0dbbe922…`, README sha
  `a2c4fc0b…`, manifest sha `39aa6f12…` (6/6 hashes + historical note
  `c655591b…`). E7 gives exact finite
  counterexamples separating GF/event/site/WF fairness across linearizations
  of one trace (`W_GF2`: 6 linearizations, 2 GF-fair / 4 not), resolving the
  Round-2 T7 infinite-linearization question.
- **Infinite/asymptotic dynamics (F5–F7).** F5's mean-field
  linear-vs-quadratic threshold classification is preserved as a mean-field
  comparison (M_Q quadratic active-active pairing leaves the invasion
  threshold `lambda=1` and can add saddle-node/bistability; M_L linear
  budding threshold
  `lambda*=(delta_A*q+beta*(delta_B-gamma))/(beta+q)`, `q=gamma+omega+delta_B`).
  At threshold equality `lambda*=0` the zero eigenvalue is neutral with
  negative trace, not linear instability (witness
  `beta=3,gamma=2,omega=0,delta_A=delta_B=1`, Jacobian `[[-4,4],[3,-3]]`,
  trace `-7`, det `0`, eigenvalues `0,-7`), whereas strictly negative
  `lambda*` has one positive eigenvalue; all finite chains absorb a.s.,
  uniqueness is numeric, and no infinite-volume theorem is claimed. F6's
  L0-L5 definition texts separate event-indexed integer horizons `h>=1` from
  continuous-time real horizons `t>0` (L1 excludes `h=0`/`t=0` as vacuous):
  L0 finite-N absorption; L1 fixed-horizon limit exists and is positive (strong
  form 1); L2 growing-horizon metastability requires limit 1 and may use
  N-dependent initial laws, while a positive-probability diagonal limit `p`
  with `0<p<1` (or `limsup<=p<1`) is explicitly **not** L2; L3 infinite-volume
  survival (event-indexed only where a jump chain exists); L4a positive
  asymptotic marginal (`limsup_{t} P_inf(site active at t)>0` or nontrivial
  upper invariant law) and L4b pathwise local survival = arbitrarily late
  activity (`P_inf(for every finite T exists t>T with site active)=1` /
  `sup{active time}=infinity` a.s.; event-indexed analog: for every finite n
  exists m>n active at event m a.s., i.e. active at arbitrarily large event
  indices a.s.), inequivalent with neither implying the other in general and
  no unqualified L4 label; "infinitely many times" is NOT equivalent to
  "arbitrarily late times" in continuous time because the bounded interval
  `[0,D_i)` contains infinitely/uncountably many times a.s. but has finite
  supremum `D_i<infinity`; L5 iterated-limit asymmetry.
  From the single seed the interval colony at `lambda=2` fails L2 in both forms
  (first-event death `1/5` for every `N>1`, `P_N(T>h)<=4/5`, coupling
  `limsup_N P_N(tau_N>t_N)<=p_1=2/3<1`; this is an upper bound only, NOT
  convergence to `2/3`: `t_N=4^N` gives exact Markov
  `P_N(tau_N>4^N)<=(2^N-1)/4^N->0`, rational witness `N=1..8`, strictly
  decreasing `<=2^{-N}`).
  F6 separates event-indexed survival `FT_ev` (`P(T>h)>0` for every finite event
  horizon) from holding-time positivity `FT_ct` (`P(tau>t)>0` for every finite
  `t`): the two-state chain has `T=1` exactly (FT_ev fails) yet
  `tau~Exp(q_1)=Exp(1)` gives `P(tau>t)=e^{-t}>0` for every finite `t` (FT_ct
  holds). Event-indexed jump chains, `T`, `FT_ev`, `E[T]` and recurrence are
  defined only for finite-state/finite-rate worlds with total exit rate
  `0<q(x)<∞` (next jump exists); death-only full occupancy on `ℤ` has
  `q(x_0)=sum_{i in Z}1=∞`, undefined `p(x,y)=q(x,y)/q(x)`, no first event,
  and undefined `T`/FT_ev (not `=1`), so only continuous-time survival is
  recorded (`P(tau>t)=1` for every finite `t`, `P(tau=∞)=1`, each fixed site
  dies a.s., finite-window `P(all sites in W inactive at ln2)=2^{-|W|}`).
  Both L4a and L4b fail for this death-only witness: marginal `e^{-t}->0`
  (exactly `1/2` at `t=ln2`), and each fixed site's active-time set is exactly
  the bounded interval `[0,D_i)` with `D_i<∞` a.s., which contains infinitely
  (indeed uncountably) many times with probability `1`
  (`contains_infinitely_many_times=true`, `P_active_at_infinitely_many_times="1"`)
  but has finite supremum (`sup_active_time_finite_a_s=true`), so the site is
  not active at arbitrarily late times (`P_active_at_arbitrarily_late_times="0"`,
  `L4b_satisfied=false`); "infinitely many times" is NOT equivalent to
  "arbitrarily late times".
  The finite-capacity `N`-site full-occupancy family is separate: finite total
  rate `N`, jump chain exists, `T_N=N` deterministically (`P(T_N>h)=1` for
  `h<N`, `0` for `h>=N`, `P(T_N=∞)=0`), `P(tau_N>ln2)=1-2^{-N}`,
  `E[tau_N]=H_N`. This family realizes continuous-time L2->1 separately via
  the explicit rational sequence `N_m=m^2`, `t_m=log m`:
  `P(tau_{N_m}>t_m)=1-(1-1/m)^{m^2}->1` with exact bound
  `0<=(1-1/m)^{m^2}<=2^{-m}->0`, alongside its deterministic `T_N=N` (so L0
  holds and event-indexed L2 holds trivially via `h_N=N-1`); it is a
  different model/initial law from the single-seed interval colony, and no
  event-indexed infinite-system limit is claimed. The new rational
  `persistence_definition_witnesses` L0-L5 block in `results.json` records
  these witnesses. Preserved: maximum simultaneous
  occupancy `K` (`P(K>=m)=u_m`, `E[K]=2` at `lambda=1/2`) vs ever-active
  recruited range `L` (`L>=K`, strict possible; tails
  `1,1/2,3/10,41/230,697/6670,...`, first-five sum `302/145>2`, certified
  `E[L] in [2.21968,2.22652]` via enumeration through `m=12` plus supermartingale
  tail certificate and independent ordered slack-state checker); general
  initial-occupancy formulas `E_k[tau]=(k+1)/(2(1-lambda))`,
  `E_k[events]=[k(1+lambda)+2lambda]/(1-lambda)` for `lambda<1` (at
  `lambda=1/2`, `k=2` gives `E_tau=3`, `E_events=8`); strict single-seed L2
  refuted in both event-indexed and continuous-time forms at `lambda=2`
  (first-event death `1/5` for every `N>1`, `P_N(T>h)<=4/5`; coupling `N-1`
  recruitments, Poisson rate `<=2*lambda`,
  `P(Poisson(2*lambda*t)>=N-1)->0`, `limsup_N P_N(tau_N>t_N)<=2/3<1`, an
  upper bound only, not convergence);
  positive-probability diagonal survival (limit `2/3`; existence-only for a
  specially chosen diagonal sequence, not universal convergence and explicitly
  NOT L2),
  fixed-horizon positive limits,
  conditioning and noncommuting iterated limits (`2/3` vs `0`); two-state
  jump-chain returns exactly `2` events vs continuous
  `1/(pi_i q_i)=(1+epsilon)/epsilon`. F6 verified 20 tests, `check_f6` 831/0,
  27 tamper probes; results sha `888e7065…`; note sha `8ebbf6b6…`; f6_core sha
  `5bf40ac5…`; f6_study sha `ce871d64…`; check_f6 sha `c5ce5829…`; test_f6 sha
  `fe285f67…`. F7 gives
  the finite topology/quenched-disorder robustness map.
- **Foundations (H3, H4).** Reservoir–closure rewriting (trap/siphon/invariant,
  609 checks/18 worlds) and transformation-semigroup foundation (648 checks)
  as independent alternative formulations.

## Incomplete or partial lanes (honest status)

- Still missing/partial: **A3** (exact extinction times note/data), **E1**
  (trace-independence note), **F4** (critical scaling note), **G2 note** (code
  verifies 343/0 but note absent), **G5**, **C5**, **B5**, **B7**, **D5**,
  **E5**, **G6 note/verifier** (code only), and **D7** partial (no verifier/
  README). The interrupted workflow receipts are preserved; absence is not
  counted as success.
- Completed Round-2 repairs: B1, B4, G4 notes/code verified (B1: 12 tests,
  `b1_verify` 693/0 checks, 12/12 probes, results sha `0031c65d…`; B4
  corrected: 1715/0 verifier checks, 15 tests, explicit history phase, current
  worktree results sha `325e6fd2…`, committed correction baseline `1ae988a5…`);
  E3 README/core/data/check/test corrected with the four fixed-horizon
  probability conventions (`P^raw_L`/`Z_L`, `P^cond_L=P^raw_L/Z_L`, raw
  sequential `q_L`/`Q_L`, normalized `q^norm_L=q_L/Q_L`; `Z_L` is the
  feasible-slice unrestricted mass — reaches horizon within budget at every
  prefix, not bare horizon completion and not `Q_L`; `Q_L` is the budgeted
  sequential completion mass; new `horizon_vs_feasible_mass_distinction` JSON
  block records C10-C14 horizon/Z/Q witnesses; identities
  `q_L=P^raw_L*rho_L`, `q^norm_L=P^cond_L*rho_L*(Z_L/Q_L)`; local clocks only
  raw up to horizon/early stopping, conditioning on `Q_L`/`Z_L` is global
  post-selection), Counterexamples 1/6 vs 1/5, 1/2 vs 1/2, site branching
  (`P_US 1/2,1/2` vs conditioned `1/3,2/3`, `P_UE` agrees), early termination
  (`rho=2`, `Q=2/3`, raw `1/3,1/3` vs conditioned `1/2,1/2`, normalized
  agrees), and **C14** restricted path6 horizon/budget 5 (action subset
  `{catalyze_3,grow_0,grow_2,nucleate_1,role_2,role_4}`, `Q=Z=1/2`, dead-end
  mass `1/2`, `rho=1`, raw UE `1/6` vs normalized/conditioned `1/3`; mixed
  `q_raw=P^cond*rho` fails `1/6=1/3`). The separate
  `rho_UE/rho_site/rho_within/rho_US` and `Q_L` condition and the normalized
  selection-information sandwich `1 <= p*b_min <= N_G` with
  `b_min=Q_UE*min B_UE` and `I_UE(w)=log2(Q_UE*B_UE(w))` are preserved (C13
  raw diagnostic `p*3=3>2` and C14 raw diagnostic `p*6=6>4` flagged
  `raw_prefix_product_upper_bound_holds_exact=false`), as are completion-mass
  normalization of fixed-horizon `P_UE`/`P_US` goal/hit/TV with raw masses and
  `Q` separate, and baseline-only static-footprint soundness (`0` failures;
  priority growth-L6 `32` path6/`40` cycle6 failures). E3 verified 17 tests,
  `check_e3` 818/0, data sha `22f3ddf4…` (770,226 bytes), E3_README sha
  `e2b27436…` (80,319 bytes), e3_core sha `2979148b…`, run_study sha
  `6f21fbb8…`, check_e3 sha `ffc0eea7…`, test_e3 sha `e6433835…`;
  `E3_MANIFEST.json` refreshed and matches 6/6 current artifact hashes plus
  historical Round2 note hash `4e0b184d…` (manifest sha `f46dbb94…`). The
  Round-2 E3 note remains the earlier historical short summary (sha
  `4e0b184d…`, 245 words; no C10-C14/four-convention wording). E6 corrected
  scheduler ordering, `W_flag` five-state memory accounting, and the raw
  weight/subprobability framework with the `W_ladder(4,2)` horizon-4 boundary
  are recorded above (19 tests, `check_e6` 525/0, 21 floats, 14 tamper probes
  rejected, 6/6 manifest hashes + historical note). G2 code verified without note
  (13 tests, verify 343/0).

## Adversarial boundary and next obligations

No lane yet demonstrates rootless autonomous cumulative organization without
supplied potential connectivity or a seed. Round-4 priorities from the
adversarial review: build one positive rootless costed self-built-link world
with matched geometric/low-diameter fabrics, stochastic damage/repair and
prevented/removed controls; replace vacuous convexity brackets; prove/bound
transfers and limit orders; complete missing G2/G6/A3/E1/F4/C5/B5/B7/D5/E5/G5;
re-observe C1/C4 and preregister multiplicity; and Lean-formalize one
load-bearing theorem with an explicit operational correspondence.
