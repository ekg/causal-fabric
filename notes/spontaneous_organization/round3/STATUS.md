# Round 3 Status

**Snapshot:** 2027-01-01, latest verification snapshot 18:03 UTC (main
`dd130b23` plus 13 uncommitted Round-2/3 lane corrections; final E3/F6
corrections sync).
**Governing vision:** `DIRECTION.md`; operator acceptance recorded in
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`.
**Verification report:** `VERIFICATION_ROUND3.md` (2027-01-01 preserved report;
latest in-file snapshot 18:03 UTC supersedes earlier in-file counts). Latest
corrected lane reruns: B4 15 tests passed (`b4_verify` 1715 checks/0 errors;
current explicit-history-phase worktree results sha `325e6fd2…`; committed
correction baseline `1ae988a5…`), A6 15 tests passed (`verify.py` PASS 24
check groups; data sha `8bfafeca…`; note sha `d14c7dc6…`; README sha
`71ce6e3c…`), B6 16 tests passed (`verify_b6` 327/327 checks, 33/33 tamper
probes; results sha `bf0cd873…`; verification sha `1f47d768…`; note sha
`b2f2ee0b…`; README sha `24deaf73…`), B1 12 tests passed (`b1_verify` 693/0
checks, 12/12 probes; results sha `0031c65d…`), F5 13 tests passed (`check_f5`
70/0; f5_results sha `97066352…`; F5_README sha `8c08fcd8…`), F6 11 tests
passed (`check_f6` 473/0, 11 tamper probes; results sha `2fee3690…`), E3
(Round-2) 15 tests passed (`check_e3` 757/0; data sha `ad22cf8f…`; E3_README
sha `6ed22b4d…`; canonical run_study no-runtime JSON sha `759eb147…`;
E3_MANIFEST.json matches 6/6 current artifact hashes, manifest sha
`9c13e26d…`).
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
(supplied diam 7,4,4,3). B6's capacity
condition applies to non-full states `1<=k<=M-1`: interior
`D(k)=1-pk-p^k` for `1<=k<M`; all non-full states have positive drift iff
`(M-1)p+p^{M-1}<1` (~`p<1/(M-1)`); full occupancy
`D(M)=1-pM-p^M-(1-p)^M <= -p^M < 0`; additional registers (larger `M`) lower
the tolerable decay probability `p` (threshold root of
`(M-1)p+p^{M-1}=1` decreases with `M`; at `p=1/16`, penultimate `k=14` at
`M=15` has `D(14)>0` while `k=19` at `M=20` has `D(19)<0`). B6 verified
327/327 checks, 33/33 tamper probes, 16 tests; results sha `bf0cd873…`,
verification sha `1f47d768…`, note sha `b2f2ee0b…`, README sha `24deaf73…`.
Geometry is not universally idle under writable damage: on complete5 two
reachable five-register goal states both constructed in 9 events require 0 vs
1 repair after breaking edge (3,4) (non-bridge vs bridge); executable
propagation distance uses exact 0-1 BFS (direct 1, relay 2; dead supplied link
potential hop 2->1 while executable stays 2). Blinded discovery audits produced
honest negative/out-of-sample boundaries; ablation and scheduler-information
theories have exact finite counterexamples (D6 `MD`/`SED` separation is enabled
by damaged value 2; raw-reset shared-event single-input-guard MGR gives
`SED=MD` in 90/90 worlds; AND-guard seeding fails 9/64 and 1080/4096). E3's
corrected additive-resource theorem preserves feasibility, combined-cost
diamonds, endpoints, remaining budget and causal classes on the feasible slice,
with only `P_UH`/`P_UC` equal to conditioned unrestricted laws. For feasible
words `w=e_0...e_{L-1}` with base prefixes `s_t` and budgeted prefixes
`(s_t,r_t)`, let `q_UE(w)=prod_t 1/|A(s_t,r_t)|`,
`q_US(w)=prod_t 1/(|S_A(s_t,r_t)|*|A_{e_t}(s_t,r_t)|)`, with completion masses
`Q_UE,Q_US<=1` (`Q<1` exactly when positive mass terminates early), and ratios
`rho_UE=prod_t |E(s_t)|/|A(s_t,r_t)|`,
`rho_site=prod_t |S(s_t)|/|S_A(s_t,r_t)|`,
`rho_within=prod_t |E_{e_t}(s_t)|/|A_{e_t}(s_t,r_t)|`,
`rho_US=rho_site*rho_within`; with `Z_UE=sum_w P_UE(w)`, `Z_US=sum_w P_US(w)`,
`q_UE=P_UE*rho_UE`, `q_US=P_US*rho_US`. Raw equality
`q_L(w)=P_L(w)/Z_L` on every feasible word iff `rho_L=1/Z_L` identically
(hence `Q_L=1`); normalized equality `q_L(w)/Q_L=P_L(w)/Z_L` iff `rho_L` is
constant (then `rho_L=Q_L/Z_L` and `Q_L=rho_L Z_L`). Conditions separate for
`L=UE` and `L=US`; constant `rho_UE` or `rho_site` does not imply constant
`rho_US` because `rho_within` is site-dependent. Exact counterexample C10
costs `1,1,2,2`, budget 3, horizon 2 gives budgeted `P_UE=P_US=1/6` vs
conditioned unrestricted `1/5` (`P_UH=P_UC=1/5`, `Q=1`, `Z=5/6`, nonconstant
`rho` 1 vs 3/2); C11 1/2 vs 1/2 (roots `a,b`, continuations `c,d` both enabled
after either root; costs `1,1,1,2`, budget 2, horizon 2) removes `d` from every
branch yet has `Q=1`, `Z=1/2`, constant `rho_UE=rho_US=2` (`rho_site=2`,
`rho_within=1`), so both laws assign `1/2` to `ac,bc` (`TV=0`). C12 site
branching: site 0 events `a` (cost 1), `b` (cost 2) mutually exclusive and
site 1 event `c` (cost 1), budget 1, horizon 1; `Q=1`, constant `rho_UE=3/2`
and `rho_site=1`, but `rho_within` is 2 on `a` and 1 on `c`, so `rho_US` is
2 vs 1; budgeted `P_US` gives `(1/2,1/2)` on `{a,c}` vs conditioned
`(1/3,2/3)`, while `P_UE` agrees at `(1/2,1/2)` (`Z_UE=2/3`, `Z_US=3/4`). C13
early termination: independent one-shot `a,b` cost 1 and `c` cost 2, budget 2,
horizon 2; feasible `{ab,ba}`, `Z=1/3`, conditioned `(1/2,1/2)`; budgeted raw
weights `(1/3,1/3)`, `Q=2/3<1` (`c` first terminates at length 1 with mass
`1/3`), constant `rho_UE=rho_site=rho_US=2` (`rho_within=1`, equal to `Q/Z=2`
not `1/Z=3`); raw weights differ from conditioned while normalized
`q/Q=(1/2,1/2)` matches conditioned. E3's selection-information theorem now
uses the normalized fixed-horizon law `P_UE(w)=q_UE(w)/Q_UE`, with
`I_UE(w)=-log2 P_UE(w)=log2(Q_UE*B_UE(w))` and
`b_min=min_{w in G}1/P_UE(w)=Q_UE*min_{w in G}B_UE(w)`; the exact certificate
is `1 <= p*b_min <= N_G` (equivalently `2^{-c} <= p <= N_G 2^{-c}` with
`c=log2 b_min`; for `Q_UE=1` this reduces to the raw prefix branch product).
Path growth L6 (`p=7/32`, `b_min=64`, `N_G=35`) reads
`1/64 <= 7/32 <= 35/64`; cycle growth L6 (`p=11/32`, `b_min=512`, `N_G=212`)
reads `1/512 <= 11/32 <= 53/128`. Fixed-horizon `P_UE`/`P_US` goal/hit
probabilities and TV are normalized by completion mass `Q` at the horizon,
with raw masses and `Q` reported separately (`P_UE_goal_raw`,
`P_US_goal_raw`, `P_UE_hit_raw`, `P_US_hit_raw`, `completion_mass_Q_UE`,
`completion_mass_Q_US`, `TV_raw_PUE_vs_PUH_word`,
`TV_raw_PUE_vs_PUS_word`); C13 has normalized `P_UE_goal=P_US_goal=1`,
`P_UE_goal_raw=P_US_goal_raw=2/3`, `Q=2/3`, normalized TV `0` and raw TV
`1/6` (`Z=1/3`, constant `rho=2`). For C13, `Q_UE=2/3`, raw `B_min=3`,
normalized `b_min=2`, `p=1`, `N_G=2`, so `p*b_min=2` satisfies the
certificate; the raw-product diagnostic `p*3=3>2` is retained and flagged
`raw_prefix_product_upper_bound_holds_exact=false`. README static-footprint
soundness is qualified: `0` failures in all tested baseline scenarios, but
priority growth-L6 has `32` (path6) and `40` (cycle6) static-footprint
independence failures (`16`/`16` at L5). E3 verified 15 tests, `check_e3`
757/0, data sha `ad22cf8f…`, E3_README sha `6ed22b4d…`, canonical run_study
no-runtime JSON sha `759eb147…`; `E3_MANIFEST.json` now matches all 6/6
current artifact hashes (manifest sha `9c13e26d…`), so the earlier
stale-manifest caveat is withdrawn. Round3Lean's one-shot bit-setting model matches
`e3_core` (`aa`/`bb` disabled, `r>=1`), compiles rc0 with standard axioms
only, and the Python witness `ab`,`ba` is legal in all variants.
Asymptotic corrections: F5's threshold equality `lambda*=0` is a neutral
zero eigenvalue with negative trace, not linear instability (witness
`beta=3,gamma=2,omega=0,delta_A=delta_B=1`, Jacobian `[[-4,4],[3,-3]]`,
trace `-7`, det `0`, eigenvalues `0,-7`), with mean-field-only and
finite-chain-absorption caveats preserved. F6 explicitly separates
event-indexed survival `FT_ev` (`P(T>h)>0` for every finite event horizon)
from holding-time positivity `FT_ct` (`P(tau>t)>0` for every finite `t`);
the two-state chain has `T=1` exactly (FT_ev fails) yet `tau~Exp(q_1)=Exp(1)`
gives `P(tau>t)=e^{-t}>0` for all finite `t` (FT_ct holds). F6 also separates
maximum simultaneous occupancy `K` (`P(K>=m)=u_m`, `E[K]=2` at `lambda=1/2`)
from ever-active recruited range `L` (tails `1,1/2,3/10,41/230,697/6670,...`,
first-five sum `302/145>2`, certified `E[L] in [2.21968,2.22652]`,
supermartingale tail certificate and independent ordered-state checker), and
gives the general initial-occupancy formulas for `lambda<1`:
`E_k[tau]=(k+1)/(2(1-lambda))`, `E_k[events]=[k(1+lambda)+2lambda]/(1-lambda)`;
at `lambda=1/2`, initial occupancy `k=2` gives `E_tau=3`, `E_events=8` (not
infinity). Strict `(L2)->1` from one seed fails at `lambda=2` (first-event
death `1/5` for every `N>1`, `P_N(T>h)<=4/5`); the coupling uses the
corrected count that reaching `N` requires at least `N-1` recruitments, with
recruitments bounded by a Poisson process of rate at most `2*lambda`, so
`P(Poisson(2*lambda*t)>=N-1)->0` and `limsup_N P_N(tau_N>t_N)<=2/3<1`.
Positive-probability diagonal survival, fixed-horizon positive limits,
conditioning and noncommuting iterated limits (`2/3` vs `0`) remain;
two-state jump returns are exactly `2` events versus continuous
`1/(pi_i q_i)=(1+epsilon)/epsilon`. No
physical/quantum/gravity lift is claimed, and no positive rootless
autonomous cumulative-organization world has yet been demonstrated beyond
calibration/constructed prototypes.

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
