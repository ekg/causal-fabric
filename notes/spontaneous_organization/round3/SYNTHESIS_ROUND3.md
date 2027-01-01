# Round 3 synthesis — Extinction, self-maintained geometry, and broader discovery

*Governing vision: `DIRECTION.md`. Operator acceptance/redirection:
`notes/autonomous_organization/dialectic/stage1/OPERATOR_ACCEPTANCE_20261231.md`;
Round-2/3 orientations. Additive synthesis; no physical/quantum/gravity claims.*

## Central question

Under what conditions can an organization maintain and develop the causal
fabric necessary for its own continued existence? Round 3 completed several
interrupted Round-2 lanes and opened parallel alternative approaches.
Verification snapshot: `VERIFICATION_ROUND3.md` (2027-01-01 preserved report;
initial 213-test snapshot with a 14:17 corrected section; the report's
A6/B4/B6/E3 entries are superseded by the current auditor-corrected reruns
below). Current corrected lane reruns: B4 15
tests passed (`b4_verify` 1715 checks/0 errors; current explicit-history-phase
worktree results sha `325e6fd2…`; committed correction baseline `1ae988a5…`),
A6 13 tests passed (`verify.py` PASS 22 check groups; data sha `e55a6e2b…`),
B6 15 tests passed (`verify_b6` 315/315, 27/27 tamper; results sha
`4e8c55be…`), E3 (Round-2) 12 tests passed (`check_e3` 396/0; data sha
`781838e2…`; E3_README sha `cfc6de57…`; manifest hashes match).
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
  seed at `lambda_c(Z)` dies a.s., and critical complete-graph scaling is
  single-seed `~(1/2)log n` versus full-occupancy `Theta(sqrt n)`. Infinite
  volume boundaries: full-occupancy `Z^d` has `P^V(tau=inf)=1` for every
  `lambda>=0`, with fixed-site infection probability tending to 0 for
  `lambda<=lambda_c`, while for `lambda>lambda_c` the full-occupancy law
  converges to a nontrivial stationary distribution with positive fixed-site
  density (not necessarily full occupancy). The `K_n` caution is preserved:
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
  maintenance-capacity bound. B4 carries an explicit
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
  Effective distance is the executable constructive-event distance (minimum
  word of `install` and `prop` events); equality with the realized graph
  shortest-path distance requires **frozen registers** (prop-only, no
  installs). On a reachable damaged complete5 realization (`H(s)=P_5`, sites
  1-4 dead, only site 0 live), the realized graph distance is
  `d_H(0,4)=4`, the frozen prop-only distance is 4, but the executable
  constructive distance is **2** via `install:3, prop:3:4`; the diameter/
  register frontier and Hamiltonian-path diameters are frozen-register
  realized-subgraph diameters. Capacity direction is corrected:
  additional realized registers lower the tolerable decay probability, not
  raise it; at `p=1/16` (`k_cap=15`), `D(14)>0` at `M=15` but `D(19)<0` at
  `M=20`. Geometry is not universally idle under writable damage: on complete5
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
  Its selection-information proof is corrected to
  `2^{-c} <= p <= N_G 2^{-c}`, equivalently `1 <= p*b_min <= N_G`
  (`b_min=2^c`); for path growth L6 (`p=7/32`, `b_min=64`, `N_G=35`) this is
  `1/64 <= 7/32 <= 35/64`, and for cycle growth L6 (`p=11/32`,
  `b_min=512`, `N_G=212`) it is `1/512 <= 11/32 <= 53/128`. Round3Lean's
  one-shot bit-setting model matches `e3_core` (`aa`/`bb` disabled, `r>=1`),
  compiles rc0 with standard axioms only, and the Python witness `ab`,`ba` is
  legal in all variants (no-resource, additive, nonadditive).
  Fixed-horizon `P_UH` and `P_UC` equal the unrestricted laws conditioned on
  the feasible slice; `P_UE` and `P_US` do not, because sequential
  resource-feasible selection re-normalises over the currently affordable
  enabled events/sites. Exact counterexample: four independent one-shot events
  with costs `1,1,2,2`, budget `3`, horizon `2` give budgeted
  `P_UE=P_US=1/6` versus `1/5` conditioned unrestricted (`P_UH=P_UC=1/5`).
  E6 gives UE/US/UH law separations, selection-attribution and state-feedback
  bounds, and unbounded reuse credit from accumulated structure; E7 gives exact
  finite counterexamples separating GF/event/site/WF fairness across
  linearizations of one trace (`W_GF2`: 6 linearizations, 2 GF-fair / 4 not),
  resolving the Round-2 T7 infinite-linearization question.
- **Infinite/asymptotic dynamics (F5–F7).** Mean-field linear-vs-quadratic
  threshold classification (explicitly mean-field, uniqueness numeric);
  L0–L5 hierarchy separating finite absorption, fixed-horizon persistence,
  growing-horizon metastability, positive recurrence and limit survival;
  noncommuting finite/infinite limits; self-generated-neighbourhood and
  repair-closed colony examples; topology/quenched-disorder robustness map.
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
- Completed Round-2 repairs: B1, B4, G4 notes/code verified (B4 corrected:
  1715/0 verifier checks, 15 tests, explicit history phase, current worktree
  results sha `325e6fd2…`; committed correction baseline `1ae988a5…`); E3
  README corrected with Counterexample 1/6 vs 1/5 and the corrected
  `2^{-c} <= p <= N_G 2^{-c}` sandwich proof (Round-2 E3 note remains the
  earlier short summary); G2 code verified without note.

## Adversarial boundary and next obligations

No lane yet demonstrates rootless autonomous cumulative organization without
supplied potential connectivity or a seed. Round-4 priorities from the
adversarial review: build one positive rootless costed self-built-link world
with matched geometric/low-diameter fabrics, stochastic damage/repair and
prevented/removed controls; replace vacuous convexity brackets; prove/bound
transfers and limit orders; complete missing G2/G6/A3/E1/F4/C5/B5/B7/D5/E5/G5;
re-observe C1/C4 and preregister multiplicity; and Lean-formalize one
load-bearing theorem with an explicit operational correspondence.
