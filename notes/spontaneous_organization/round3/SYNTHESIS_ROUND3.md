# Round 3 synthesis — Extinction, self-maintained geometry, and broader discovery

*Governing vision: `DIRECTION.md`. Operator acceptance/redirection:
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`;
Round-2/3 orientations. Additive synthesis; no physical/quantum/gravity claims.*

## Central question

Under what conditions can an organization maintain and develop the causal
fabric necessary for its own continued existence? Round 3 completed several
interrupted Round-2 lanes and opened parallel alternative approaches.
Verification snapshot: `VERIFICATION_ROUND3.md` (2027-01-01 preserved report;
latest in-file snapshot 18:03 UTC supersedes earlier in-file counts; HEAD
`dd130b23` plus 13 uncommitted Round-2/3 lane corrections). Latest
corrected lane reruns: B4 15 tests passed (`b4_verify` 1715 checks/0 errors;
current explicit-history-phase worktree results sha `325e6fd2…`; committed
correction baseline `1ae988a5…`), A6 15 tests passed (`verify.py` PASS 24
check groups; data sha `8bfafeca…`; note sha `d14c7dc6…`; README sha
`71ce6e3c…`), B6 16 tests passed (`verify_b6` 327/327 checks, 33/33 tamper
probes; results sha `bf0cd873…`; verification sha `1f47d768…`; note sha
`b2f2ee0b…`; README sha `24deaf73…`), B1 12 tests passed (`b1_verify` 693/0
checks, 12/12 probes; results sha `0031c65d…`), E3 (Round-2) 15 tests passed
(`check_e3` 757/0; data sha `ad22cf8f…`; E3_README sha `6ed22b4d…`; canonical
run_study no-runtime JSON sha `759eb147…`; E3_MANIFEST.json matches 6/6
current artifact hashes, manifest sha `9c13e26d…`), F5 13 tests passed
(`check_f5` 70/0; f5_results sha `97066352…`; F5_README sha `8c08fcd8…`), F6
11 tests passed (`check_f6` 473/0, 11 tamper probes; results sha `2fee3690…`).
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
  `p-p^{M-1}(1-p)+(1-p)^M` at `k=M-1`. "Self-built" connectivity still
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
  the feasible slice; `P_UE` and `P_US` do not, because sequential
  resource-feasible selection re-normalises over the currently affordable
  enabled events/sites. For feasible words `w=e_0...e_{L-1}` with base prefixes
  `s_t` and budgeted prefixes `(s_t,r_t)`, let
  `q_UE(w)=prod_t 1/|A(s_t,r_t)|`,
  `q_US(w)=prod_t 1/(|S_A(s_t,r_t)|*|A_{e_t}(s_t,r_t)|)`, with completion
  masses `Q_UE,Q_US<=1` (`Q<1` exactly when positive mass terminates early),
  and ratios `rho_UE=prod_t |E(s_t)|/|A(s_t,r_t)|`,
  `rho_site=prod_t |S(s_t)|/|S_A(s_t,r_t)|`,
  `rho_within=prod_t |E_{e_t}(s_t)|/|A_{e_t}(s_t,r_t)|`,
  `rho_US=rho_site*rho_within`; with `Z_UE=sum_w P_UE(w)`, `Z_US=sum_w P_US(w)`,
  `q_UE=P_UE*rho_UE` and `q_US=P_US*rho_US`. Then raw equality
  `q_L(w)=P_L(w)/Z_L` on every feasible word iff `rho_L=1/Z_L` identically
  (hence `Q_L=1`); normalized equality `q_L(w)/Q_L=P_L(w)/Z_L` iff `rho_L` is
  constant (then `rho_L=Q_L/Z_L` and `Q_L=rho_L Z_L`). Conditions separate for
  `L=UE` and `L=US`; constant `rho_UE` or `rho_site` does not imply constant
  `rho_US` because `rho_within` is site-dependent. **C10 (1/6 vs 1/5)**:
  independent one-shot events costs `1,1,2,2`, budget `3`, horizon `2` give
  budgeted `P_UE=P_US=1/6` vs conditioned `1/5` (`P_UH=P_UC=1/5`), `Q=1`,
  `Z=5/6`, nonconstant `rho` (`1` vs `3/2`). **C11 (1/2 vs 1/2)**: roots
  `a,b` (`a:0->1`, `b:0->2`), continuations `c,d` both enabled after either
  root, costs `1,1,1,2`, budget `2`, horizon `2`; affordability removes `d`
  from each branch, yet `Q=1`, `Z=1/2`, `rho_UE=rho_US=2` constant
  (`rho_site=2`, `rho_within=1`), both laws assign `1/2` to `ac,bc` (`TV=0`).
  **C12 site branching**: site 0 events `a` (cost 1), `b` (cost 2) mutually
  exclusive and site 1 event `c` (cost 1), budget `1`, horizon `1`; `Q=1`,
  `rho_UE=3/2` constant and `rho_site=1` constant, but `rho_within` is `2` on
  `a` and `1` on `c`, so `rho_US` is `2` vs `1`; budgeted `P_US` gives
  `(1/2,1/2)` on `{a,c}` vs conditioned `(1/3,2/3)`, while `P_UE` agrees at
  `(1/2,1/2)` (`Z_UE=2/3`, `Z_US=3/4`). **C13 early termination**: independent
  one-shot `a,b` cost 1 and `c` cost 2, budget `2`, horizon `2`; feasible
  `{ab,ba}`, `Z=1/3`, conditioned `(1/2,1/2)`; budgeted raw weights
  `(1/3,1/3)`, `Q=2/3<1` (`c` first terminates at length 1 with mass `1/3`),
  `rho_UE=rho_site=rho_US=2` constant (`rho_within=1`), equal to `Q/Z=2` not
  `1/Z=3`; raw weights differ from conditioned while normalized `q/Q=(1/2,1/2)`
  matches conditioned. Latest E3 correction: fixed-horizon `P_UE`/`P_US`
  goal/hit probabilities and TV are normalized by the completion mass `Q` at
  the horizon, with raw subprobability masses and `Q` reported separately
  (`P_UE_goal_raw`, `P_US_goal_raw`, `P_UE_hit_raw`, `P_US_hit_raw`,
  `completion_mass_Q_UE`, `completion_mass_Q_US`, `TV_raw_PUE_vs_PUH_word`,
  `TV_raw_PUE_vs_PUS_word`). C13 therefore has normalized fixed-horizon goal
  probability `1` and normalized TV `0`; raw goal `2/3` and raw TV `1/6` are
  retained as raw fields (`Q=2/3`, `Z=1/3`, constant `rho=2`). README
  static-footprint soundness is qualified: `0` failures in all tested baseline
  scenarios, but the serialised priority scheduler has `32` (path6) and `40`
  (cycle6) static-footprint independence failures at growth-L6 (`16`/`16` at
  L5), because priority can disable events that static footprints mark
  independent; only the operational relation captures actual local
  commutation across scheduler restrictions. E3's selection-information theorem
  uses the normalized fixed-horizon law `P_UE(w)=q_UE(w)/Q_UE`, with
  `I_UE(w)=-log2 P_UE(w)=log2(Q_UE*B_UE(w))` and
  `b_min=min_{w in G}1/P_UE(w)=Q_UE*min_{w in G}B_UE(w)`; exact certificate
  `1 <= p*b_min <= N_G` (equivalently `2^{-c} <= p <= N_G 2^{-c}` with
  `c=log2 b_min`; for `Q_UE=1` this reduces to the raw prefix branch product).
  Path growth L6 (`p=7/32`, `b_min=64`, `N_G=35`) gives
  `1/64 <= 7/32 <= 35/64`, and cycle growth L6 (`p=11/32`, `b_min=512`,
  `N_G=212`) gives `1/512 <= 11/32 <= 53/128`. For C13, `Q_UE=2/3`, raw
  `B_min=3`, normalized `b_min=2`, `p=1`, `N_G=2`, so `p*b_min=2` holds; the
  raw-product diagnostic `p*3=3>2` is retained and flagged
  `raw_prefix_product_upper_bound_holds_exact=false`. Fixed-horizon DP gives
  normalized `P_UE_goal=P_US_goal=1` with raw `P_UE_goal_raw=P_US_goal_raw=2/3`
  and `Q_UE=Q_US=2/3`. Round3Lean's one-shot bit-setting
  model matches `e3_core` (`aa`/`bb` disabled, `r>=1`), compiles rc0 with
  standard axioms only, and the Python witness `ab`,`ba` is legal in all
  variants (no-resource, additive, nonadditive).
  E6 gives UE/US/UH law separations, selection-attribution and state-feedback
  bounds, and unbounded reuse credit from accumulated structure; E7 gives exact
  finite counterexamples separating GF/event/site/WF fairness across
  linearizations of one trace (`W_GF2`: 6 linearizations, 2 GF-fair / 4 not),
  resolving the Round-2 T7 infinite-linearization question.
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
  uniqueness is numeric, and no infinite-volume theorem is claimed. F6
  separates event-indexed survival `FT_ev` (`P(T>h)>0` for every finite event
  horizon) from holding-time positivity `FT_ct` (`P(tau>t)>0` for every finite
  `t`): the two-state chain has `T=1` exactly (FT_ev fails) yet
  `tau~Exp(q_1)=Exp(1)` gives `P(tau>t)=e^{-t}>0` for every finite `t` (FT_ct
  holds). F6 separates maximum simultaneous occupancy `K` (`P(K>=m)=u_m`,
  `E[K]=2` at `lambda=1/2`) from ever-active recruited range `L` (`L>=K`,
  strict possible; at `lambda=1/2`, `P(L>=m)=1,1/2,3/10,41/230,697/6670,...`,
  first-five sum `302/145>2`, certified `E[L] in [2.21968,2.22652]` via exact
  enumeration through `m=12` plus a proved supermartingale tail certificate,
  independently checked on ordered slack states), and gives general
  initial-occupancy formulas for `lambda<1`:
  `E_k[tau]=(k+1)/(2(1-lambda))`,
  `E_k[events]=[k(1+lambda)+2lambda]/(1-lambda)`; at `lambda=1/2`, initial
  occupancy `k=2` gives `E_tau=3` and `E_events=8` (not infinity). Strict
  `(L2)->1` from a single seed is refuted at `lambda=2` (first-event death
  `1/5` for every `N>1`, `P_N(T>h)<=4/5`); the coupling uses the corrected
  count that reaching `N` requires at least `N-1` recruitments, with
  recruitments bounded by a Poisson process of rate at most `2*lambda`,
  giving `P(Poisson(2*lambda*t)>=N-1)->0` and
  `limsup_N P_N(tau_N>t_N)<=2/3<1`. Positive-probability diagonal survival,
  fixed-horizon positive limits, conditioning, and noncommuting iterated
  limits (`2/3` vs `0`) remain; two-state jump-chain returns are exactly `2`
  events versus continuous `1/(pi_i q_i)=(1+epsilon)/epsilon`. F7 gives the
  finite topology/quenched-disorder robustness map.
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
  E3 README/core/data/check/test corrected with Counterexamples 1/6 vs 1/5,
  1/2 vs 1/2, site branching (`P_US 1/2,1/2` vs conditioned `1/3,2/3`,
  `P_UE` agrees), and early termination (`rho=2`, `Q=2/3`, raw `1/3,1/3` vs
  conditioned `1/2,1/2`, normalized agrees), the separate
  `rho_UE/rho_site/rho_within/rho_US` and `Q_L` condition, the normalized
  fixed-horizon selection-information sandwich `1 <= p*b_min <= N_G` with
  `b_min=Q_UE*min B_UE` and `I_UE(w)=log2(Q_UE*B_UE(w))` (C13 raw diagnostic
  `p*3=3>2` flagged `raw_prefix_product_upper_bound_holds_exact=false`), and
  the completion-mass normalization of fixed-horizon `P_UE`/`P_US` goal/hit
  probabilities and TV with raw masses+`Q` retained separately; static-footprint
  soundness is qualified to baseline scenarios (`0` failures) with priority
  growth-L6 failures (`32` path6, `40` cycle6). E3 verified 15 tests,
  `check_e3` 757/0, data sha `ad22cf8f…`, E3_README sha `6ed22b4d…`, canonical
  run_study no-runtime JSON sha `759eb147…`; `E3_MANIFEST.json` now matches
  6/6 current artifact hashes (manifest sha `9c13e26d…`) and the earlier
  stale-manifest/no-match caveat is withdrawn; Round-2 E3 note remains the
  earlier short summary. G2 code verified without note (13 tests, verify 343/0).

## Adversarial boundary and next obligations

No lane yet demonstrates rootless autonomous cumulative organization without
supplied potential connectivity or a seed. Round-4 priorities from the
adversarial review: build one positive rootless costed self-built-link world
with matched geometric/low-diameter fabrics, stochastic damage/repair and
prevented/removed controls; replace vacuous convexity brackets; prove/bound
transfers and limit orders; complete missing G2/G6/A3/E1/F4/C5/B5/B7/D5/E5/G5;
re-observe C1/C4 and preregister multiplicity; and Lean-formalize one
load-bearing theorem with an explicit operational correspondence.
