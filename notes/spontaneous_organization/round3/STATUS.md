# Round 3 Status

**Snapshot:** 2027-01-01, latest verification snapshot 21:05 UTC (HEAD
`21164af3` plus the 16 uncommitted E6/F6/B6 correction files; only the eight
summary documents modified by this sync).
**Governing vision:** `DIRECTION.md`; operator acceptance recorded in
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`.
**Verification report:** `VERIFICATION_ROUND3.md` (2027-01-01 preserved report;
latest in-file snapshot 21:05 UTC supersedes earlier in-file counts). Latest
corrected lane reruns: E3 (Round-2) 17 tests passed (`check_e3` 818/0; data sha
`22f3ddf4…`, 770,226 bytes; E3_README sha `e2b27436…`, 80,319 bytes; e3_core
`2979148b…`; run_study `6f21fbb8…`; check_e3 `ffc0eea7…`; test_e3 `e6433835…`;
new `horizon_vs_feasible_mass_distinction` JSON block; E3_MANIFEST refreshed,
matches 6/6 current artifact hashes + historical Round2 note hash `4e0b184d…`,
manifest sha `f46dbb94…`), E6 19 tests passed (`check_e6` 525 checks/0
failures, 21 display floats, 14 tamper probes rejected; data sha `0dbbe922…`;
E6_README sha `a2c4fc0b…`; manifest sha `39aa6f12…`, 6/6 hashes + historical note
`c655591b…`), F6 20 tests passed (`check_f6` 831/0, 27 tamper probes; results sha
`888e7065…`; note sha `8ebbf6b6…`; new rational `persistence_definition_witnesses`
L0-L5/L4a-L4b block plus `markov_t_N_4_pow_N_witness`; f6_core `5bf40ac5…`;
f6_study `ce871d64…`; check_f6 `c5ce5829…`; test_f6 `fe285f67…`). Other lanes last
recorded: B4 15 tests passed (`b4_verify` 1715 checks/0 errors; current
explicit-history-phase worktree results sha `325e6fd2…`; committed
correction baseline `1ae988a5…`), A6 15 tests passed (`verify.py` PASS 24
check groups; data sha `8bfafeca…`; note sha `d14c7dc6…`; README sha
`71ce6e3c…`), B6 17 tests passed (`verify_b6` 332/332 checks, 35/35 tamper
probes; results sha `bf0cd873…`; verification sha `f111d345…`; note sha
`a97546a1…`; README sha `24deaf73…`; test_b6 `f6b7079f…`; verify_b6
`f7e09124…`), B1 12 tests passed (`b1_verify` 693/0
checks, 12/12 probes; results sha `0031c65d…`), F5 13 tests passed (`check_f5`
70/0; f5_results sha `97066352…`; F5_README sha `8c08fcd8…`).
`Round2Central`, `LaneCExtinction`, `Round3Lean` compile rc0 with standard
axioms only (Round3Lean sha `e038e79a…`).
**Adversarial report:** `ADVERSARIAL_REVIEW_ROUND3.md`.

## Complete Round-3 lanes

A5, A6, A7, B6, C6, C7, D6, E6, E7, F5, F6, F7, H3, H4. Round-2 repairs
completed: B1, B4, E3 README correction, G4; G2 code verified but note absent.
B4 was independently corrected and re-verified (1715/0 checks, 15 tests,
explicit `first_distinction_available` phase; current worktree results sha
`325e6fd2…`, committed correction baseline `1ae988a5…`). D7 is partial.

## Incomplete / missing lanes (not counted as successes)

A3, E1, F4, G5, C5, B5, B7, D5, E5, G6 note/verifier, G2 note, D7 verifier/
README. A subset of workers was interrupted after time-boxing; files present
are partial and must be completed or replaced before claiming those lanes.

## Current scientific bottom line

Finite-state extinction obstruction and measure-dependent lifetime scaling are
scoped and verified (A6 exact mean at `gamma=0` carries the `1/lambda` factor;
`E1(n)=(1/delta) sum_{j=1}^n lambda^{j-1}/j^alpha ->
Li_alpha(lambda)/(delta lambda)` for `lambda<1`; at
`alpha=beta=0,delta=1,lambda=1/2`, `E1(n)=2(1-2^{-n})->2`; critical transfer
is restricted to full-occupancy boxes, a single finite seed at
`lambda=lambda_c(Z^d)` dies a.s. for all `d>=1` (path/ring `d=1`
specialization `lambda_c(Z)=lambda_c(Z^1)`), and critical complete-graph
scaling is single-seed `~(1/2)log n` vs full-occupancy `Theta(sqrt n)`;
full-occupancy `Z^d` has `P^V(tau=inf)=1` for every `lambda>=0`, with fixed-site
infection probability tending to 0 for `lambda<=lambda_c(Z^d)`, while for
`lambda>lambda_c(Z^d)` the full-occupancy law converges to a nontrivial
stationary distribution with positive fixed-site density (not necessarily full
occupancy). Matched-budget degree accounting is preserved:
`B=2*beta*|E|/n=beta*average_degree` matches average per-node capacity/
uniform-seed initial activation rate, not average degree or degree
distribution (n=8: ring `C_8` avg degree `2`, `beta=B/2`; star `S_7` avg degree
`7/4`, `beta=4B/7`, ratio `8/7`; path `P_8` matches star in avg degree `7/4`
and `beta=4B/7` but not degree distribution/diameter); path/ring matched
thresholds are `b_c=2*lambda_c(Z)` (`d=1`), ring `beta=b/2` size-independent,
path `beta_n=b*n/(2(n-1))` size-dependent with finite-n critical budget
`2*lambda_c(n-1)/n<b_c` and only the monotone full-occupancy lower bound
transferring. The `K_n` caution
is preserved: finite-`n` statements only, no locally finite infinite `K_n`
limit, and the mean-field ODE/density is a moment closure, not a probability
measure. On the star, hub seed `(1,0)` has first-event extinction `1/(N+1)` at
unit rates (`1/(1+lambda*N)` general) vs leaf seed `(0,1)` `1/2`
(`1/(1+lambda)` general); conditional on hub survival over any fixed positive
interval `[0,t]`, `L_t ~ Bin(N,p_t)` with
`p_t=(beta/(beta+delta))(1-e^{-(beta+delta)t})>0`, so a macroscopic leaf
population forms w.h.p. The earlier claim that macroscopic initialization is
necessary for hub-seed high-probability exponential survival is withdrawn;
for a leaf seed the fixed `1/(1+lambda)` early-extinction precludes an
unconditional `P_n(tau>e^{bn})->1`. Exact star bridge probability
`9502720/27544209<25/68<e^{-1}` preserved). Geometry layers
separate and costed register accounting is exact: B1's n=4 matched-cost
comparison distinguishes allowed links (potential pairs) from active links
(realized registers): exhaustive 64-subset enumeration gives four labeled
vertex-transitive allowed-link sets that reach `O_common` (three labeled
4-cycles with 4 allowed links; `K4` with 6; two isomorphism classes), so the
rootless fixed allowed-link minimum is 4 while the rootless active minimum is
3; under active-link cap 3, rootless fixed `F_K4_common_cap3` (all 6 pairs
allowed, <=3 active) reaches `O_common` at cost 16 identically to `A_cap3`
(16/34/43/17 across high_nucleation/high_formation/high_communication/
balanced), whereas `F_C4_cap3`, `F_K4_strict_cap3` and cap<=2 fail; CE2 is
corrected: `F_star0::star3` ties `A::star3` in accessibility (16) and repair
profile (min 2, avg 5/2, max 4) but not in lifetime (295.0425 vs 2307.2046
expected events under high_nucleation). B4 carries explicit history
phase semantics (`seed_i` only on empty history at initial all-zero; after any
event including extinction all seeds disabled; auditor word
`seed_0,form_01,decay_node_0,seed_1,conduct_1_to_0,renew_01` rejected at
zero-indexed step 3 `seed_1` on all topologies; conduct-only accessibility 0
for intact active closure, not hop distance 1; same full six-kind alphabet in
prevented/removed controls). B6 observer worlds require active link registers
and live enablers for propagation and live endpoints for installation; direct
all-live is unreachable (all-live maintenance null; max reachable support 3
bits, computed interleaved reset cycle 3 writes) while relay all-live is
reachable (5 bits, 5 writes). The full-reset `n+e` identity requires the
interleaved-reset assumption and is an exact-restoration identity (simultaneous
reset is absorbing); predicate recovery has lower bound `2n-1` regardless of
`e>=n-1`, with five-site cycle exact Dijkstra 10 exact vs 9 predicate (5 signal
propagations + 4 register reinstalls), and spanning tree 9 vs 9. Effective
propagation distance is measured from the current live source set `L(s)`:
`D_prop(s,v)=min_{u in L(s)} d_H(u,v)`, with
`D_cons(s,v)<=D_prop(s,v)<=d_H(u0,v)`; source-specific equality requires `u0`
to be a nearest live source (e.g. `L(s)={u0}`), and executable equality
additionally requires no install shortcut (sufficient: frozen registers/
prop-only alphabet). On the reachable damaged complete5 `P_5` with unique live
source `{0}`, `d_H(0,4)=4`, prop-only 4, constructive 2 via `install:3,
prop:3:4`; with live sites `{0,3}`, `d_H(0,4)=4` but `d_H(3,4)=1` and
`prop:9:4` makes site 4 live in one step, so prop-only and constructive
distance are both 1 (frozen registers alone are insufficient); diameter
frontier and Hamiltonian diameters are frozen-register realized-subgraph
diameters. Moore scope: the Moore bound constrains `(n,Delta,D)` by
`n<=M_{Delta,D}`; at n=8, `Delta=3` it permits `D=2` (`M_{3,2}=10`) and
excludes only `D=1` (`M_{3,1}=4<8`), so it is not a blanket exclusion of
diameter 2 for bounded degree: `wagner_M8` has max degree 3 and supplied
diameter 2 and realizes diameter 2 at all 12 registers (`M=20`), while
path8/cycle8/grid2x4/cube_Q3 cannot reach diameter 2 by subgraph monotonicity
(supplied diam 7,4,4,3). Vertex-connectivity register-price qualification
(correction record item 10): the degree-sum price `ceil((k+1)n/2)` applies only
for `k>=1` (`κ>=2`); for `k=0` (`κ>=1`, plain connectivity) the exact minimum
is `n−1` (a spanning tree), not `ceil(n/2)`: complete8 connectivity price is
7 not 4, and K5/K6/K8 `κ=1` minima are 4/5/7; the exact register-price table
adds a `κ>=1` column (n=8 all 7, n=6 all 5); `complete_graph_witnesses` cover
only `κ=2,3`; the Harary caveat is range `2<=κ<n`, not `κ=1`. Added verifier
checks `kappa1_spanning_tree:complete8`, `kappa1_spanning_tree:cycle8`,
`kappa23_complete8_values`, `complete_kappa1_n_minus_1`,
`complete_witnesses_scope_kappa_ge_2`, tamper probes `kappa=1 complete8 price
7->4`/`kappa=1 cycle8 price 7->4`, and test
`test_kappa1_connectivity_price_is_n_minus_1`. B6's capacity
condition applies to non-full states `1<=k<=M-1`: interior
`D(k)=1-pk-p^k` for `1<=k<M`; all non-full states have positive drift iff
`(M-1)p+p^{M-1}<1` (~`p<1/(M-1)`); full occupancy
`D(M)=1-pM-p^M-(1-p)^M <= -p^M < 0`; additional registers (larger `M`) lower
the tolerable decay probability `p` (threshold root of
`(M-1)p+p^{M-1}=1` decreases with `M`; at `p=1/16`, penultimate `k=14` at
`M=15` has `D(14)>0` while `k=19` at `M=20` has `D(19)<0`). Correction record
item 9 fixes the complete8 diameter-1 `M=36` capacity formula to
`35p+p^{35}<1` (theorem `(M-1)p+p^{M-1}<1`); the `M=15/16/20/36` formulas
`14p+p^{14}`, `15p+p^{15}`, `19p+p^{19}`, `35p+p^{35}` are verified and
`results.json` is unchanged. B6 verified
332/332 checks, 35/35 tamper probes, 17 tests; results sha `bf0cd873…`,
verification sha `f111d345…`, note sha `a97546a1…`, README sha `24deaf73…`,
test_b6 sha `f6b7079f…`, verify_b6 sha `f7e09124…`.
Geometry is not universally idle under writable damage: on complete5 two
reachable five-register goal states both constructed in 9 events require 0 vs
1 repair after breaking edge (3,4) (non-bridge vs bridge); executable
propagation distance uses exact 0-1 BFS (direct 1, relay 2; dead supplied link
potential hop 2->1 while executable stays 2). Blinded discovery audits produced
honest negative/out-of-sample boundaries; ablation and scheduler-information
theories have exact finite counterexamples (D6 `MD`/`SED` separation is enabled
by damaged value 2; raw-reset shared-event single-input-guard MGR gives
`SED=MD` in 90/90 worlds; AND-guard seeding fails 9/64 and 1080/4096). E3's corrected additive-resource theorem preserves feasibility, combined-cost
diamonds (`c(a)+c(b)<=r`), endpoints, remaining budget and causal classes on
the feasible slice, with only `P_UH`/`P_UC` equal to the unrestricted laws
conditioned on the feasible slice. Four fixed-horizon objects are
distinguished: raw unrestricted weights `P^raw_L` with mass
`Z_L=sum_{w in H_L^R} P^raw_L(w)`, normalized conditional
`P^cond_L=P^raw_L/Z_L`, raw sequential budgeted weights `q_L` with completion
mass `Q_L=sum_{w in H_L^R} q_L(w)`, and normalized sequential
`q^norm_L=q_L/Q_L`. `Z_L` is the **raw unrestricted feasible-slice mass**: the
probability the unrestricted local law produces a length-`L` word in `H_L^R`,
i.e. reaches horizon `L` **and** stays within the resource budget at every
prefix; it is **not** the bare horizon-completion mass and **not** merely "no
branch stops before `L`" (equivalently `Z_L=1` iff every unrestricted branch
reaches horizon `L` and stays resource-feasible through `L`). `Q_L` is the
**budgeted sequential completion mass** under budgeted local selection (a
different law and a different event); `Z_L` and `Q_L` need not agree. Exact
horizon-versus-feasible-mass witnesses: C10 base horizon mass `1` (both
UE/US), `Z=5/6`, `Q=1`; C11 `1` vs `Z=1/2`, `Q=1`; C12 `1` vs `Z_UE=2/3`,
`Z_US=3/4`, `Q=1`; C13 `1` vs `Z=1/3`, `Q=2/3`; C14 dead-end control base
horizon=`Z=Q=1/2` (budget non-binding). With
`rho_UE=prod_t |E_t|/|A_t|`, `rho_site=prod_t |S_t|/|S_A,t|`,
`rho_within=prod_t |E_{e_t,t}|/|A_{e_t,t}|`, `rho_US=rho_site*rho_within`,
the exact identities are `q_UE=P^raw_UE*rho_UE`, `q_US=P^raw_US*rho_US` and
`q^norm_L=P^cond_L*rho_L*(Z_L/Q_L)`; raw sequential equals conditioned iff
`rho_L=1/Z_L` identically (hence `Q_L=1`), normalized sequential equals
conditioned iff `rho_L` is constant (value `Q_L/Z_L`). Local event/site clocks
implement only raw sequential selection up to stopping at the horizon or early
termination; conditioning on completion `Q_L` or unrestricted mass `Z_L`
requires global post-selection/renormalization (`P_UH`/`P_UC` likewise require
global counting). C10 (1/6 vs 1/5), C11 (1/2 vs 1/2), C12 (site branching,
`P_US 1/2,1/2` vs conditioned `1/3,2/3`, `P_UE` agrees) and C13 (early
termination, `Q=2/3`, raw `(1/3,1/3)` vs conditioned `(1/2,1/2)`, normalized
agrees) are preserved. **C14** restricted path6 horizon/budget 5 with action
subset `{catalyze_3,grow_0,grow_2,nucleate_1,role_2,role_4}` has four legal
goal words, dead-end prefixes of total mass `1/2`, `Q=Z=1/2`, `rho=1`, raw UE
weights `{1/6,1/6,1/12,1/12}`, normalized/conditioned UE
`{1/3,1/3,1/6,1/6}`, raw US `{1/4,1/8,1/16,1/16}`, normalized/conditioned US
`{1/2,1/4,1/8,1/8}`; on a raw-`1/6` word `q_UE=1/6=(1/6)*1` and
`q^norm_UE=1/3=(1/3)*1*(1/2)/(1/2)`, while mixing `q_raw=P^cond*rho` falsely
asserts `1/6=1/3`. The compact `horizon_vs_feasible_mass_distinction` JSON
block records the executable C10-C14 horizon/Z/Q witnesses. The normalized
selection-information sandwich is preserved
(`b_min=Q_UE*min B_UE`, `1<=p*b_min<=N_G`; C13 raw `p*3=3>2` and C14 raw
`p*6=6>4` flagged false), as are fixed-horizon goal/hit/TV normalization by
`Q` with raw masses and `Q` separated, baseline-only static-footprint
soundness, and Round3Lean's narrower feasibility/quotient core. E3 verified 17
tests, `check_e3` 818/0, data sha `22f3ddf4…` (770,226 bytes), E3_README sha
`e2b27436…` (80,319 bytes), e3_core sha `2979148b…`, run_study sha `6f21fbb8…`,
check_e3 sha `ffc0eea7…`, test_e3 sha `e6433835…`; `E3_MANIFEST.json`
refreshed and matches 6/6 current artifact hashes plus historical Round2 note
hash `4e0b184d…` (manifest sha `f46dbb94…`). The Round-2 E3 note remains the
earlier historical short summary (hash `4e0b184d…`, 245 words; no
C10-C14/four-convention wording).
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
`policy_goal_law` default to raw subprobability weights with `normalize=True`
giving completion-conditioned laws. `W_ladder(4,2)`
horizon 4 evaluated by both uniform UE/US kernels yields exactly two
length-4 words (all-good goal plus last-stage poison), raw each `1/16`,
total/completion mass `1/8`, early-termination mass/deficit `7/8` (dropped
stage0/1/2 poison branches masses `1/2,1/4,1/8`), normalized `P^cond` each
`1/2`, raw goal mass `1/16`, completion-conditioned goal probability `1/2`,
and goal-conditional mass `1` on the unique goal word; the terminal-history
calculation `q=1/16` and KL `log2 16` remains valid. New JSON block
`fixed_horizon_early_termination_ladder4`; 14 tamper probes.
E6 gives UE/US/UH separations with corrected ordering `q_UH < q_US < q_UE`
everywhere (`W_tri`: `q_UH=3/5 < q_US=5/8 < q_UE=2/3`; forcing costs
`log2(3/2) (UE) < log2(8/5) (US) < log2(5/3) (UH)`; `W_site` reverses to
`q_US=1/2 > q_UE=q_UH=1/3`, so no universal site/event ordering),
selection-attribution and state-feedback bounds, and unbounded reuse credit.
`W_flag` has five executable states (three decision: initial `0`, first-event
memory `1/2`; two terminal: goal `3`, fail `4`); the one-bit reading counts
only the first-event memory distinction between states `1` and `2`, while the
separate initial decision phase contributes `(1/3)log2(32/27)` bits, state `1`
contributes `0`, and state `2` contributes `1/3` bit, totalling `log2(4/3)`.
E6 verified 19 tests, `check_e6` 525 checks/0 failures (21 display floats,
14 tamper probes rejected); data sha `0dbbe922…`, README sha `a2c4fc0b…`,
manifest sha `39aa6f12…` (6/6 artifact hashes + historical note
`c655591b…`).
Asymptotic corrections: F5's threshold equality `lambda*=0` is a neutral
zero eigenvalue with negative trace, not linear instability (witness
`beta=3,gamma=2,omega=0,delta_A=delta_B=1`, Jacobian `[[-4,4],[3,-3]]`,
trace `-7`, det `0`, eigenvalues `0,-7`), with mean-field-only and
finite-chain-absorption caveats preserved. F6's L0-L5 definition texts are
separated by horizon type: L0 finite-N absorption; L1 fixed-horizon limit
exists and is positive (strong form 1), with event-indexed integer horizons
`h>=1` distinct from continuous-time real horizons `t>0` and `h=0`/`t=0`
excluded as vacuous; L2 growing-horizon metastability requires limit 1 and
may use N-dependent initial laws, while a positive-probability diagonal
limit `p` with `0<p<1` (or `limsup<=p<1`) is explicitly **not** L2; L3
infinite-volume survival (event-indexed only where a jump chain exists); L4a
positive asymptotic marginal (`limsup_{t} P_inf(site active at t)>0` or a
nontrivial upper invariant law) and L4b pathwise local survival = arbitrarily
late activity (`P_inf(for every finite T exists t>T with site active)=1` /
`sup{active time}=infinity` a.s.; event-indexed analog: for every finite n
exists m>n active at event m a.s., i.e. active at arbitrarily large event
indices a.s.), inequivalent with neither implying the other in general and no
unqualified L4 label; "infinitely many times" is NOT equivalent to
"arbitrarily late times" in continuous time because the bounded interval
`[0,D_i)` contains infinitely/uncountably many times a.s. but has finite
supremum `D_i<infinity`; L5 iterated-limit asymmetry. From the single
seed the interval colony at `lambda=2` fails L2 in both forms (first-event
death `1/5` for every `N>1`, `P_N(T>h)<=4/5`, coupling
`limsup_N P_N(tau_N>t_N)<=p_1=2/3<1`; this is an upper bound only, NOT
convergence to `2/3`: `t_N=4^N` gives exact Markov
`P_N(tau_N>4^N)<=(2^N-1)/4^N->0`, rational witness `N=1..8`, strictly
decreasing `<=2^{-N}`). F6 also separates
event-indexed survival `FT_ev` (`P(T>h)>0` for every finite event horizon)
from holding-time positivity `FT_ct` (`P(tau>t)>0` for every finite `t`);
the event-indexed jump chain, `T`, `FT_ev`, `E[T]` and recurrence are defined
only for finite-state/finite-rate worlds with total exit rate `0<q(x)<∞`
(next jump exists). Death-only full occupancy on `ℤ` has `q(x_0)=sum_{i in
Z}1=∞`, undefined `p(x,y)=q(x,y)/q(x)`, no first event, and undefined
`T`/FT_ev (not `=1`); only continuous-time survival is recorded (`P(tau>t)=1`
for every finite `t`, `P(tau=∞)=1`, every fixed site dies a.s., finite-window
`P(all sites in W inactive at ln2)=2^{-|W|}`). Both L4a and L4b fail for
this death-only witness: marginal `e^{-t}->0` (exactly `1/2` at `t=ln2`), and
each fixed site's active-time set is exactly the bounded interval `[0,D_i)`
with `D_i<∞` a.s., which contains infinitely (indeed uncountably) many times
with probability `1` (`contains_infinitely_many_times=true`,
`P_active_at_infinitely_many_times="1"`) but has finite supremum
(`sup_active_time_finite_a_s=true`), so the site is not active at arbitrarily
late times (`P_active_at_arbitrarily_late_times="0"`, `L4b_satisfied=false`);
"infinitely many times" is NOT equivalent to "arbitrarily late times". The finite-capacity `N`-site
full-occupancy family is separate: finite total rate `N`, jump chain exists,
`T_N=N` deterministically, `P(T_N>h)=1` for `h<N` and `0` for `h>=N`,
`P(T_N=∞)=0`, `P(tau_N>ln2)=1-2^{-N}`, `E[tau_N]=H_N`. This family realizes
continuous-time L2->1 separately via the explicit rational sequence
`N_m=m^2`, `t_m=log m`: `P(tau_{N_m}>t_m)=1-(1-1/m)^{m^2}->1` with exact
bound `0<=(1-1/m)^{m^2}<=2^{-m}->0`, alongside its deterministic `T_N=N`
(so L0 holds and event-indexed L2 holds trivially via `h_N=N-1`); it is a
different model/initial law from the single-seed interval colony, and no
event-indexed infinite-system limit is claimed. The new rational
`persistence_definition_witnesses` L0-L5 block in `results.json` records
these witnesses. Preserved: two-state `T=1` FT_ev failure vs `tau~Exp(1)`,
FT_ct holds (`P(tau>t)=e^{-t}>0`); `K` vs `L` separation (`P(K>=m)=u_m`,
`E[K]=2` at `lambda=1/2`; tails `1,1/2,3/10,41/230,697/6670,...`, first-five
sum `302/145>2`, certified `E[L] in [2.21968,2.22652]`, supermartingale tail
certificate and independent ordered-state checker); general initial-occupancy
formulas for `lambda<1`: `E_k[tau]=(k+1)/(2(1-lambda))`,
`E_k[events]=[k(1+lambda)+2lambda]/(1-lambda)` (at `lambda=1/2`, `k=2` gives
`E_tau=3`, `E_events=8`); strict single-seed L2 refuted in both forms at
`lambda=2` (first-event death `1/5` for every `N>1`, `P_N(T>h)<=4/5`; coupling
`N-1` recruitments with Poisson rate `<=2*lambda`,
`limsup_N P_N(tau_N>t_N)<=2/3<1`, an upper bound only, not convergence);
positive-probability diagonal persistence (limit `2/3`; existence-only for a
specially chosen diagonal sequence, not universal convergence and explicitly
NOT L2), fixed-horizon positive limits,
conditioning and noncommuting iterated limits (`2/3` vs `0`); two-state jump
returns exactly `2` events vs continuous `1/(pi_i q_i)=(1+epsilon)/epsilon`.
F6 verified 20 tests, `check_f6` 831/0, 27 tamper probes; results sha
`888e7065…`; note sha `8ebbf6b6…`; f6_core sha `5bf40ac5…`; f6_study sha
`ce871d64…`; check_f6 sha `c5ce5829…`; test_f6 sha `fe285f67…`. No physical/quantum/gravity lift is
claimed, and no positive rootless autonomous cumulative-organization world has
yet been demonstrated beyond calibration/constructed prototypes.

## Immediate Round-4 obligations

1. Complete the missing Round-3 lanes and note/verifier gaps committed to above.
2. Build and adversarially verify one positive rootless self-maintaining world
   with costed self-built links, matched geometric and low-diameter fabrics,
   stochastic damage/repair, prevented/removed controls and non-vacuous
   organization measure.
3. Prove transfer/limit-order theorems rather than only finite analogs; pair
   each central Lean theorem with an explicit operational correspondence.
4. Re-observe C1/C4 under blinded protocols, preregister multiplicity, and
   finish representation-invariant blind-pair tests.
