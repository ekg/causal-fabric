# Round 3 Status

**Snapshot:** 2027-01-01, main integration after Round-2 completion drive.
**Governing vision:** `DIRECTION.md`; operator acceptance recorded in
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`.
**Verification report:** `VERIFICATION_ROUND3.md` (2027-01-01 preserved report;
initial 213-test snapshot with a 14:17 corrected section; the report's
A6/B4/B6/E3 entries are superseded by the current corrected reruns below).
Current auditor-corrected lane reruns: B4 15 tests passed (`b4_verify`
1715 checks/0 errors; explicit-history-phase worktree results sha `325e6fd2…`;
committed correction baseline `1ae988a5…`), A6 13 tests passed (`verify.py` PASS
22 check groups; data sha `e55a6e2b…`), B6 15 tests passed (`verify_b6` 315/315,
27/27 tamper; results sha `4e8c55be…`), E3 (Round-2) 12 tests passed
(`check_e3` 396/0; data sha `781838e2…`; E3_README sha `cfc6de57…`; manifest
hashes match). `Round2Central`, `LaneCExtinction`, `Round3Lean` compile rc0
with standard axioms only (Round3Lean sha `e038e79a…`).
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
is restricted to full-occupancy boxes, a single finite seed at `lambda_c(Z)`
dies a.s., and critical complete-graph scaling is single-seed `~(1/2)log n`
vs full-occupancy `Theta(sqrt n)`; full-occupancy `Z^d` has
`P^V(tau=inf)=1` for every `lambda>=0`, with fixed-site infection probability
tending to 0 for `lambda<=lambda_c`, while for `lambda>lambda_c` the
full-occupancy law converges to a nontrivial stationary distribution with
positive fixed-site density (not necessarily full occupancy). The `K_n` caution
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
separate and costed register accounting is exact: B4 carries explicit history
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
distance is the executable constructive-event distance (`install`+`prop`); it
equals realized graph distance only with frozen registers (prop-only). On the
reachable damaged complete5 `P_5` example, graph distance `d_H(0,4)=4` and
frozen prop-only distance 4, but executable constructive distance is 2 via
`install:3, prop:3:4`; diameter-frontier and Hamiltonian diameters are
frozen-register realized-subgraph diameters. B6's capacity
condition applies to non-full states `1<=k<=M-1`: interior
`D(k)=1-pk-p^k` for `1<=k<M`; all non-full states have positive drift iff
`(M-1)p+p^{M-1}<1` (~`p<1/(M-1)`); full occupancy
`D(M)=1-pM-p^M-(1-p)^M <= -p^M < 0`; additional registers lower the tolerable
decay probability (at `p=1/16`, `D(14)>0` at `M=15` but `D(19)<0` at `M=20`).
Geometry is not universally idle under writable damage: on complete5 two
reachable five-register goal states both constructed in 9 events require 0 vs
1 repair after breaking edge (3,4) (non-bridge vs bridge); executable
propagation distance uses exact 0-1 BFS (direct 1, relay 2; dead supplied link
potential hop 2->1 while executable stays 2), and equality with realized graph
distance requires frozen registers. Blinded discovery audits produced
honest negative/out-of-sample boundaries; ablation and scheduler-information
theories have exact finite counterexamples (D6 `MD`/`SED` separation is enabled
by damaged value 2; raw-reset shared-event single-input-guard MGR gives
`SED=MD` in 90/90 worlds; AND-guard seeding fails 9/64 and 1080/4096). E3's
corrected additive-resource theorem preserves feasibility, combined-cost
diamonds, endpoints, remaining budget and causal classes on the feasible slice,
with only `P_UH`/`P_UC` equal to conditioned unrestricted laws; exact
counterexample costs `1,1,2,2`, budget 3, horizon 2 gives budgeted
`P_UE=P_US=1/6` vs conditioned unrestricted `1/5` (`P_UH=P_UC=1/5`). E3's
selection-information proof is corrected to
`2^{-c} <= p <= N_G 2^{-c}`, equivalently `1 <= p*b_min <= N_G`
(`b_min=2^c`); path growth L6 reads `1/64 <= 7/32 <= 35/64` and cycle growth
L6 reads `1/512 <= 11/32 <= 53/128`. Round3Lean's one-shot bit-setting model
matches `e3_core` (`aa`/`bb` disabled, `r>=1`), compiles rc0 with standard
axioms only, and the Python witness `ab`,`ba` is legal in all variants.
Asymptotic definitions separate finite absorption, metastability and limit
persistence. No physical/quantum/gravity lift is claimed, and no positive
rootless autonomous cumulative-organization world has yet been demonstrated
beyond calibration/constructed prototypes.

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
