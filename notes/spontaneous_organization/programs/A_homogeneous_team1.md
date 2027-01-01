# A_homogeneous_team1 — Lane A initial prototype and rule search

*Research record, 2026-12-31. Additive artifact for the Spontaneous,
Self-Maintaining Organization program. Scope: Lane A (homogeneous universes),
team 1. All code and data are under
`experiments/spontaneous_organization/lanes/a_homogeneous/`; this note is the
only file written outside that directory.*

## 0. Orientation record (cites `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can a
   universe of locally interacting, initially interchangeable components
   spontaneously develop persistent, differentiated organization, without a
   root, privileged site, developmental sequence, preassigned role, or supplied
   target shape? What does the causal fabric have to supply, and what is
   actually generated? This note addresses the *minimal* end of that question:
   what can simple homogeneous local-event rules do, and what are the exact
   finite-system symmetry obstructions? (Cf. `SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
   lane A; `notes/spontaneous_organization/orientation.md`.)
2. **Alternatives and assumptions.** Apparent order can be supplied by (i) the
   declared interaction graph `E` (potential connectivity), (ii) a state-label
   bias or cyclic winner relation in the local law, (iii) a symmetric-looking
   but state-asymmetric pure initial condition, (iv) scheduler information or
   a non-uniform event law, (v) a local stochastic coin, or (vi) measurement
   that counts designated target sites/roles. We therefore separate **law
   symmetry**, **initial-condition symmetry**, **individual-realization
   symmetry** and **distribution symmetry**; compare complete (no geometry)
   against ring (declared 1D) interaction sets; use exact finite Markov
   semantics; and state every supplied structure explicitly.
3. **What counts as advance, boundary or failure.** Advance: exact definitions
   and an implication map for the four symmetry layers, a concrete exhaustive
   prototype search over simple homogeneous rules, exact symmetry-breaking and
   repair boundaries, and controls that separate pattern from noise/static
   artifacts. Boundary: finite distribution symmetry; zero spatial order on the
   complete graph for every state; deterministic equivariant pair rules cannot
   split an equal pair; simple pair-state worlds do not reach self-maintaining,
   self-enabling or cumulative organization. Failure: encoding a target shape,
   counting target sites/roles, treating linearization counts as physical
   histories, or claiming anti-alignment order as novel when it is established
   anti-voter/antiferromagnetic physics.
4. **Avoiding count/checklist progress.** The result is not a theorem/test
   count. Classification uses a multi-entry profile (heterogeneity, spatial
   order, behavioral partition stability, exact recurrent/absorbing structure,
   repair/noise response), not a single success scalar; every high-scoring
   control (pure noise, frozen seeded alternating state) is reported. Tests
   are verification scaffolding; the conceptual claims are T1–T6 and the
   boundary/controls interpretation.
5. **Unresolved and redirection.** No decay/maintenance closure, no
   self-generated connectivity or boundary, no persistent functional roles,
   no unbounded/cumulative family, no geometry generation, and no scheduler-
   information theorem (Lane B). The ring is supplied geometry; its alternating
   order is a minimal pairwise anti-alignment phenomenon, not emergent spatial
   dimension. Next Lane A/C work should add history-dependent local states,
   decay/repair closure, larger/asymptotic families, and representation-level
   invariants; Lane F should test thresholds/scaling beyond `n<=10`.

---

## 1. Exact finite semantics

A **homogeneous pair-event universe** is `U = (V, E, Q, K, pi_E, mu_0)`:

* `V` is a finite set of `n` interchangeable components;
* `E ⊂ {{u,v} : u≠v ∈ V}` is a **declared, supplied** interaction-index set;
* `Q` is a finite local state set;
* `K` is a Markov kernel on `Q²`, swap-equivariant:
  `K((a,b),(c,d)) = K((b,a),(d,c))` for all `a,b,c,d ∈ Q`. The same `K` is used
  for every event, component and time; it depends only on the states of the
  selected pair and never on component identity, degree, root, global state,
  developmental stage or role;
* `pi_E` is the event distribution (uniform on `E` unless declared otherwise);
* `mu_0` is an initial distribution on `Q^V`.

A **local event** chooses `e={u,v} ~ pi_E` and samples
`(x'_u,x'_v) ~ K(x_u,x_v)`, leaving all other coordinates unchanged. The
global transition kernel is

`P(x,y) = Σ_{e={u,v}∈E} pi_E(e) K((x_u,x_v),(y_u,y_v)) 1[y_{V\e}=x_{V\e}]`.

**Time is the event index**; there is no synchronous global update and no
primitive physical clock. Event histories are words in `E`; two words differing
by adjacent swaps of disjoint pairs are **causally equivalent** (a Mazurkiewicz
trace), because disjoint pair transformations commute. We implement exact
`Fraction` matrices for n≤5 and dense float matrices for exact-classification
for small n; every Markov-chain number reported below is from the exact finite
chain (except the explicitly labelled Monte Carlo behavioral summaries).

**Declared specializations.** `E =` all pairs is the complete graph `K_n`: no
geometry is supplied and the law has full `S_n` site symmetry. `E =` cycle
edges is the ring `C_n`: a declared vertex-transitive 1D geometry (supplied
potential connectivity). Neither is generated by the dynamics. No target
pattern, target site set, root or preassigned role is used by any rule or
measure in the search.

A deterministic equivariant pair kernel cannot split an equal input pair:
swap-equivariance forces `K(q,q)` to be a symmetric output `(r,r)`. Thus any
local randomness that turns two identical components into different local
states requires either a stochastic equivariant kernel or an externally
supplied pair orientation/asymmetry. This distinction is used in T2 below.

---

## 2. Symmetry layers and exact theorems

Let `G_V = Aut(E)` and
`G_Q = {τ ∈ Sym(Q) : K((τa,τb),(τc,τd)) = K((a,b),(c,d)) ∀a,b,c,d}`.
The **law symmetry group** is `G_law = G_V × G_Q`, acting by
`((σ,τ)·x)_{σ(v)} = τ(x_v)`. For `K_n`, `|G_V| = n!`; for `C_n`, `|G_V| = 2n`.
For `XX-stay` (split rule) on binary states, `|G_Q|=2` (complement `0↔1`), so
`|G_law| = 2 n!` on `K_n` and `4n` on `C_n`.

* **Law symmetry** is the symmetry of `(E,K,pi_E)`; it is `G_law` here.
* **Initial-condition symmetry** of a pure state `x_0` is
  `Stab_{G_law}(x_0)`; initial-distribution symmetry is invariance of `mu_0`
  under `G_law`. Note that the pure all-0 state is site-uniform but breaks the
  state-swap part of `G_law` for `XX-stay`.
* **Individual-realization symmetry** is the stabilizer of a realized trajectory
  `(x_0,…,x_T)`; for labeled histories this is typically trivial even when the
  ensemble law and every marginal distribution are symmetric.
* **Distribution symmetry** is invariance of the path/state distribution under
  `G_law`.

**T1 (finite distribution symmetry).** If `mu_0` is `G_law`-invariant and `P`
is `G_law`-equivariant, then `mu_t = mu_0 P^t` is `G_law`-invariant for every
finite `t`, and so is every finite path law. Proof: `P(gx,gy)=P(x,y)`; hence
`mu_t(gy)=Σ_x mu_t(x)P(x,g^{-1}y)=Σ_x mu_{t-1}(g^{-1}x)P(g^{-1}x,y)=mu_t(y)`.
Consequently no finite homogeneous symmetric world exhibits distribution-level
spontaneous symmetry breaking; asymmetric pure states arise only from broken
initial/law symmetry, conditioning/selection, or as individual members of a
symmetric ensemble. This is the elementary finite-system counterpart of
Fraser's point that a finite equilibrium distribution respects the Hamiltonian
symmetry while realizations can be long-lived asymmetric (Fraser 2016,
pp. 593–596, 600–603; see §5).

**T2 (equal pairs under deterministic equivariant kernels).** If `K` is
deterministic and swap-equivariant, `K(q,q) = (r,r)` for some `r`; equal
selected pairs cannot become mixed. Stochastic equivariant kernels can split an
equal pair (the `X` action in G36), and this local coin is a real
symmetry-breaking source. Global heterogeneity can still be generated by
deterministic equivariant rules via pair flips and domain formation; T2 only
excludes within-pair splitting.

**T3 (operational measures are relabeling-invariant, not role counts).** The
measures used here are all invariant under `G_law` (for the declared `E`) and
invariant under any bijection of state labels: composition entropy `H_Q`
(entropy of empirical local-state counts); `spatial_order(x;E) =
disagreement_fraction_E(x) − baseline_disagreement(x)`, where the baseline is
the hypergeometric probability that two distinct uniformly sampled components
differ; equal-edge/defect counts; behavioral-partition entropy of component
history classes; adjusted Rand index (ARI) between partitions in two windows;
stabilizer/orbit sizes; exact absorption/repair probabilities. None refers to a
target pattern, target site, root or named role. Behavioral classes are
defined by observed histories, not supplied roles. (Behavioral-partition
summaries are exploratory Monte Carlo; see §4.)

**T4 (complete graph has no spatial order).** For `E =` all pairs and any state
with counts `n_q`, the fraction of disagreeing complete-graph pairs is exactly
`1 − Σ_q n_q(n_q−1)/(n(n−1))`, which equals the baseline; hence
`spatial_order(x; all pairs) = 0` identically for every `x` and every kernel.
The complete graph can support composition heterogeneity only, never spatial
domains. This is the exact prototype analogue of the warning in `DIRECTION.md`
not to equate low diameter/all-pairs communication with spatial dimension.

**T5 (split rule `XX-stay`: exact ring and complete-graph characterization).**
Let `Q={0,1}`, `K(00)=½(01)+½(10)`, `K(11)=½(01)+½(10)`, and mixed pairs
identity. On `C_n`:

* (a) `e(x) = # equal edges` is non-increasing on every positive transition,
  with `Δe ∈ {0,−2}`. (Only equal edges act; the selected equal edge becomes
  mixed, and the other edge incident to the flipped endpoint changes equality
  by `±1`.)
* (b) `e ≡ n (mod 2)`; the minimum is `e=0` for even n and `e=1` for odd n.
  For even n the minimal states are the two alternating configurations, both
  absorbing; for odd n the minimal set `R_n` has `2n` one-defect states
  (choose the equal edge and its common value), on which the defect moves one
  step and flips type; `R_n` is a single irreducible cycle with self-loops and
  uniform stationary distribution.
* (c) Every state reaches the minimal-e set almost surely. Proof sketch: if
  `e > min`, either two equal edges are adjacent (selecting one and flipping
  its shared endpoint with probability 1/2 reduces `e` by 2), or all equal
  edges are isolated and defects make lazy random walks on the finite ring and
  collide almost surely, producing adjacent equal edges; induction reduces
  `e`. Exhaustively checked exactly for `n=4..10`.
* (d) From all-0, even n gives absorption probability 1/2 on each alternating
  state (rotation by one maps the two and fixes all-0, and commutes with the
  law); odd n absorbs into `R_n` with probability 1. On rings, exact expected
  absorption times from all-0 are 7.0 (n=4), 22.8077 (n=6), 53.3627 (n=8).
* (e) Recurrent-state orbit sizes: even alternating state orbit size 2, stabilizer
  `2n` (out of `4n`); odd one-defect state orbit size `2n`, stabilizer 2.
  Sampled full histories have stabilizer 1 (trivial) for `C_5,C_6` at length 5–6.
  Mean `spatial_order` is `(n−2)/(2(n−1))` (even) and `(n−3)/(2n)` (odd);
  `H_Q = 1` (even) and values `.97095,.98523,.99108` for n=5,7,9 (odd).
* (f) On `K_n` the count `k` of 1s is a birth-death chain with upward rate
  `C(n−k,2)/C(n,2)` and downward rate `C(k,2)/C(n,2)`; the closed class is
  `{1,…,n−1}` with stationary weights proportional to
  `C(n−1,k−1) C(n−2,k−1)/k` (symmetric under `k↔n−k`); `spatial_order=0`
  identically (T4). It is an active fluctuating coexistence with no spatial
  organization and symmetry-broken individual counts, not a spatial pattern.

**T6 (no target encoding in the search).** G36 consists of all binary
swap-equivariant structural pair rules whose equal-pair action is one of
stay / flip-both / fair split and whose mixed-pair action is one of stay /
swap / copy0 / copy1 (`3·3·4=36`; 16 deterministic when split is excluded).
No rule mentions a preferred site, target configuration, parity, ring position
or role; `spatial_order` and the other measures are generic. Any pattern found
is therefore not inserted by a target-shape term. (The ring itself is supplied;
that is exactly the T4/complete-vs-ring comparison.)

---

## 3. Exhaustive G36 search (n=4,5,6; declared complete and ring)

`prototype_search.py` computes the exact full transition matrix, reachable and
recurrent classes, frozen/active status, exact class stationary macro means,
orbit sizes, and absorption probabilities from all-0. Over 36 rules × 3 sizes
= 108 model instances per interaction graph:

| profile (`interaction|tag`, n=4,5,6 pooled) | count /108 |
|---|---|
| `cycle|static_from_all0` | 36 |
| `cycle|frozen_homogeneous` | 12 |
| `cycle|frozen_heterogeneous_no_spatial_order` | 1 |
| `cycle|frozen_spatial_order` | 10 |
| `cycle|active_heterogeneous_no_spatial_order` | 11 |
| `cycle|active_spatial_clustering` | 14 |
| `cycle|active_spatial_order` | 24 |
| `complete|static_from_all0` | 36 |
| `complete|frozen_homogeneous` | 13 |
| `complete|frozen_heterogeneous_no_spatial_order` | 4 |
| `complete|active_heterogeneous_no_spatial_order` | 55 |

* 12 rules are static from all-0 on both graphs for all tested sizes:
  `SS-stay, SS-swap, SS-copy0, SS-copy1, SF-stay, SF-swap, SF-copy0, SF-copy1,
  SX-stay, SX-swap, SX-copy0, SX-copy1` (the first character is the equal-00
  action; `S` leaves all-0 frozen).
* Only six rules have the full state-swap `C_2` symmetry:
  `SS-stay, SS-swap, FF-stay, FF-swap, XX-stay, XX-swap`.
* On `K_n` every profile has `spatial_order = 0` identically (T4), yet 55/108
  non-static instances are active heterogeneous coexistence; on `C_n` 24/108
  show active positive spatial order, 14/108 active spatial clustering, and
  10/108 frozen spatial order.
* Representatives retained for scaling and experiments:
  `SS-stay` (identity/static), `SS-swap` (conservative swap),
  `FF-stay` (deterministic flip-both), `XX-stay` (local split),
  `XS-stay` (split only from 00; stochastic sequential freezing),
  `FS-stay` (00→11 deterministic freezing), `XX-copy1` (split plus copy).

Selected exact scaling (`data/scaling_results.json`): `XX-stay` on `C_n` has
exactly the even/odd behavior of T5 for n=4..10 (even: two absorbing classes
size 1, absorption .5/.5; odd: one active class size 2n; mean spatial order
`(n−2)/(2(n−1))` or `(n−3)/(2n)`). On `K_n` the active class has size
`2^n−2` (n=4:14; n=6:62; n=8:254) and `spatial_order=0`. `FF-stay` on even
rings is active with class sizes 6,20,70,252 (n=4,6,8,10) and mean spatial
order `−1/9, −0.08, −0.0612, −0.0494`; its alternating states are unreachable
from all-0. `XS-stay` produces many frozen heterogeneous absorbing classes
(17 at n=6, 46 at n=8, 122 at n=10) with small positive mean spatial order
(~.11–.13), i.e. stochastic sequential freezing rather than clean alternation.

---

## 4. Symmetry-breaking, asymmetry-source and control experiments

All numbers in this section are exact finite-chain results unless marked
`MC-exploratory`.

### 4.1 E1 — four symmetry layers (`XX-stay`, n=4,5,6)

* Exact equivariance `P(gx,gy)=P(x,y)` for every state and every explicit law
  group element: **0 violations** (n=4,5 exhaustive `Fraction` check; n=6 cycle
  also 0).
* Exact distribution symmetry for `mu_iid` (uniform on `{0,1}^n`) and
  `mu_constmix = ½δ_all0 + ½δ_all1`: **0 violations** for t=0..6 on C4,C5,C6
  and K4,K5 (all layers exact Fractions).
* Pure all-0 is site-exchangeable (0 violations under site permutations only,
  t=0..6) but **not** `G_law`-invariant: full-law violation begins at 1 at t=0
  and decays (e.g. C4 t=6: 1/128; C5 t=6: 407/15625; K5 t=6: 2333/250000).
  The stationary distribution is `G_law`-invariant (verified to <1e-15; also
  exact by symmetry), so this initial-condition asymmetry is transient for
  words whose stationary distribution sits symmetrically over the phase orbit.
* `|G_law|`: C4 16, K4 48, C5 20, K5 240, C6 24, K6 1440. Pure all-0
  stabilizer equals the site-symmetry order (8,24,10,120,12,720), orbit size 2
  under full `G_law`; recurrent state orbits are size 2 (even alternating),
  10/14/18 for C5/C7/C9 one-defect states, and `2·C(n,k)` for complete-graph
  count states (K4 k=1: 8; K5 k=1: 10). Sampled length-5/6 histories have
  stabilizer 1 on C4/C5/C6 (orbit = full law group), while K4/K5 samples had
  stabilizer 2 (orbit 24/120). Thus *history* symmetry is much more broken than
  *state* or *distribution* symmetry — the key four-layer distinction.

### 4.2 E2 — what supplies the asymmetry?

* **Local stochastic split vs deterministic flip-both.** On C4/C6, `XX-stay`
  from all-0 reaches the two alternating absorbing states with .5/.5 and
  `spatial_order` 1/3,2/5. `FF-stay` from all-0 reaches only an active class
  (size 6 at C4, 20 at C6) with mean `spatial_order` −1/9, −0.08; the
  alternating states (e=0) are unreachable from all-0. Local split randomness
  is doing real work (T2), though deterministic pair flips can still produce
  active heterogeneous domains.
* **Initial-condition asymmetry.** From the fixed seed `(1,0,0,0)` on C4,
  `XX-stay` absorbs into the two alternating states with probabilities
  .25/.75 (phase bias); from all-0 it is .5/.5; from a uniformly random seed
  location it returns to .5/.5. Deterministic `SS-copy1` is static from all-0
  (P[all0,all0]=1) but from the seed reaches all-1 with probability 1.
* **Site-indexed law asymmetry (non-homogeneous control).** Replacing the fair
  local split by "flip the lower-index endpoint with probability p" on C4
  yields absorbing probability that site 0 is 1: .5 (p=.5), .65625 (p=.75),
  .828 (p=.9), 1.0 (p=1). Labels choose the phase. This control is explicitly
  excluded from spontaneous homogeneous organization.
* **Event-law asymmetry.** Weighting edges incident to site 0 by 2 (C4) leaves
  asymptotic phase probabilities .5/.5 but changes finite-step occupancy:
  `P(site0=1 at t=1)` is .25 (uniform scheduler) vs 1/3 (biased scheduler).
  Scheduler asymmetry biases trajectories even when it does not bias the
  absorbing orbit.
* **Fixed single-edge schedule.** Scheduling only edge `{0,1}` from all-0
  produces frozen local defect states `(0,1,0,0)`/`(1,0,0,0)` with .5/.5; no
  domain spreads. A non-uniform fixed schedule is law-asymmetric and destroys
  the collective order; a group-averaged schedule restores the symmetric
  distribution.

### 4.3 E3 — static, noisy, voter and complete-graph controls

* Identity `SS-stay` on C6: 64 frozen classes; all-0 `H_Q=0`, `spatial_order=0`;
  seeded alternating state gives `H_Q=1`, `spatial_order=0.4` but is frozen
  and unreachable from all-0.
* Pure reset noise on C6 (each event resets the selected pair uniformly): one
  class of 64, exact uniform stationary, exact mean `H_Q=0.86483`, mean
  `spatial_order≈0`; high composition/partition entropy with no spatial
  structure.
* Voter rule on C6: static from all-0; recurrent states are the two consensus
  configurations; `spatial_order=0` at consensus.
* Same split rule, same n=6 and matched budget: C6 has two frozen alternating
  states with `H_Q=1`, `spatial_order=0.4`; K6 has one active class size 62
  with `H_Q=0.94443` and `spatial_order=0` identically. Fast global
  communication produces coexistence, not spatial order.
* **Noise melting (C6, split mixed with reset noise at rate ε).** Stationary
  mean `spatial_order` falls .4000 (ε=0), .3644 (.01), .2758 (.05), .2169
  (.10), .1333 (.25), .0683 (.50), 0 (1.0); `H_Q` falls 1.0 → .86483.
  On K6 `spatial_order` stays 0 for all ε. Single-site perturbed alternating
  state repair probability in the ordered set at h=40: .89997 (ε=0; eventual
  absorption is 1), .81737 (.01), .58216 (.05), .41437 (.10), .20532 (.25),
  .09547 (.50), .03125 (1.0).
* **Repair without continuous noise.** For `XX-stay` on C_n, expected
  absorption times from all-0: n=4:7, n=6:22.8077, n=8:53.3627; mean expected
  repair times from single-site perturbations: 6,15,28 (C4,C6,C8); finite
  h=40 repair probabilities .99848,.89997,.77656. Odd n=5,7: absorption times
  4,10.1538; repair times 2,5; h=40 .999999,.99511. This is *state-level*
  repair/return to the minimal-e recurrent set, not maintenance with decay or
  component-role memory.

### 4.4 E4 — operational profiles, behavioral MC, cyclic law-asymmetry probe

`MC-exploratory` (fixed RNG seed 20261231; n_runs=400 unless stated; window=4,
lag=12, horizon=60/80; reported with SD; these are not exact-chain theorems):

| regime | mean H_Q | mean spatial_order | behavioral partition H | partition ARI (lag 12) |
|---|---|---|---|---|
| split C6 alternating (400 runs) | 1.000 | .400 | 1.000 | 1.000 |
| split C7 defect (300 runs) | .985 | .2857 | 1.172 ± .246 | .528 ± .325 |
| split K6 stationary (400 runs) | .945 | 0 | 1.525 ± .345 | .024 ± .262 |
| pure reset noise C6 (400 runs) | .866 | −.0004 | 1.898 ± .380 | .019 ± .247 |
| identity static all-0 C6 (5 runs) | 0 | 0 | 0 | 1.000 |
| identity frozen seeded alternating (5 runs) | 1.000 | .400 | 1.000 | 1.000 |

Interpretation: no single scalar works. Pure noise maximizes behavioral
partition entropy but has no spatial order or stable partition; frozen seeded
alternation matches the split regime on all static measures but was supplied by
initial asymmetry and has no repair or spontaneous reachability; the split ring
is the only regime reachable from all-0 with stable behavioral partition and
positive spatial order; the complete graph and noisy worlds show high
composition/behavioral entropy with no spatial structure; static identity
trivial partition gets ARI=1 by definition. This is why the lane reports a
profile plus exact reachability/repair and controls rather than a target-site or
role count.

**Ternary cyclic-dominance probe.** `cyclic_dominance_kernel` (0 beats 1,
1 beats 2, 2 beats 0; equal pairs stay) has state symmetry size 3 (C3, not S3);
for n=4,5 on both C_n and K_n all recurrent classes are the three consensus
states (exact). All-0 is static (initial state breaks C3). Thus a law-level
cyclic state asymmetry alone does not yield persistent diversity at these
sizes; making biodiversity robust requires spatial/mobility conditions (as in
Reichenbach et al. 2007, §5). This is a boundary/negative probe, not a
self-organization success.

---

## 5. Literature engagement (primary sources read; prior art and novelty check)

All web evidence below was obtained with `web_search` and `fetch_content`; quotes
are from the fetched primary/author PDFs or publisher text, with page numbers
where the PDF pagination was available.

* **Anonymous finite-state pairwise protocols (prior art for our model class).**
  D. Angluin, J. Aspnes, D. Eisenstat, E. Ruppert, "The Computational Power of
  Population Protocols", *Distributed Computing* 20(4):279–304 (2007),
  DOI 10.1007/s00446-007-0040-2, arXiv:cs/0608084. Fetched
  https://arxiv.org/pdf/cs/0608084 (34 pp.). Abstract (p.1): "anonymous
  finite-state agents stably compute a predicate of the multiset of their inputs
  via two-way interactions in the all-pairs family of communication networks."
  §1 (p.1): "finite-state agents interact in pairs chosen by an adversary, with
  both agents updating their state according to a joint transition function."
  §2.1 (p.3): "the all-pairs interaction graph has the least computational
  power, in the sense that it may be simulated in any other connected
  interaction graph", and "probabilistic population protocols, in which a
  uniform random choice of pairs to interact replaces the fairness condition."
  §2.2 (p.4): "agents ... finite-state ... the description of the protocol
  cannot depend on the number of agents ... transition rule that depends only
  on the states of the two interacting agents ... effectively anonymous."
  *Relation:* our `U` is an anonymous finite-state pairwise population protocol
  with an explicitly declared interaction index set and finite-state pair
  kernel. The semilinearity theorem is prior art about stable computation, not
  about spatial order; our T4/T5 comparison of complete vs ring does not
  contradict it. We claim no new population-protocol computability result.

* **Anonymous networks, symmetry breaking and randomized symmetry breaking.**
  A. Itai and M. Rodeh, "Symmetry breaking in distributive networks", STOC 1981,
  DOI 10.1109/SFCS.1981.41 (PDF:
  https://csaws.cs.technion.ac.il/~itai/publications/lord/all.pdf), abstract p.1:
  "If the processors are indistinguishable then there exists no deterministic
  algorithm to solve the problem [leader election on a ring]. To overcome this
  difficulty, probabilistic algorithms are proposed. The algorithms may run
  forever but they terminate within finite time on the average." M. Yamashita
  and T. Kameda, "Computing on Anonymous Networks, Part I: Characterizing the
  Solvable Cases", *IEEE Trans. Parallel and Distributed Systems* 7(1):69–89
  (1996), PDF https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf, abstract
  p.1 and p.2: "In anonymous networks, the processors do not have identity
  numbers... In terms of a new graph property called 'symmetricity'..."; p.2:
  "there is a network (e.g., the 4-node ring network) for which the leader
  election problem is unsolvable, i.e., there exists no deterministic
  distributed leader election algorithm, even if it is allowed to construct an
  algorithm specific to the network". D. Angluin, "Local and Global
  Properties in Networks of Processors", STOC 1980, pp.82–93,
  DOI 10.1145/800141.804655 (bibliographic record; cited in Yamashita–Kameda
  as the source of the 4-node-ring impossibility).
  *Relation:* randomization is the established way to break symmetry in
  anonymous rings; our fair split coin is a local probabilistic symmetry-
  breaking mechanism of the same general kind. We make no novelty claim for
  probabilistic symmetry breaking or leader-election impossibility.

* **Anti-voter, checkerboards and zero-temperature antiferromagnets (closest
  prior art to T5).** D. Aldous, *Reversible Markov Chains and Random Walks on
  Graphs*, Ch.14 §14.4 "The antivoter model",
  https://www.stat.berkeley.edu/~aldous/RWG/Book_Ralph/Ch14.S4.html (chapter
  dated 10 March 1994). In §14.4, the antivoter rule chooses a vertex and sets
  its opinion to the opposite of a random neighbour's; Prop. 14.19 states: "On
  a bipartite graph with bipartition (A,A^c) the stationary distribution is
  P(η_v=1 ∀v∈A, η_v=−1 ∀v∈A^c)=P(η_v=−1 ∀v∈A, η_v=1 ∀v∈A^c)=1/2 and
  c(v,w)=−1 for each edge." §14.4.2 gives the complete-graph count chain on
  states `{1,2,…,n−1}` with rates `i→i+1: (n−i)(n−1−i)/(n(n−1))` and
  `i→i−1: i(i−1)/(n(n−1))`. N. Gantert, M. Löwe, J. E. Steif, "The voter model
  with anti-voter bonds", *Ann. Inst. H. Poincaré Probab. Statist.* 41(4):767–780
  (2005), DOI 10.1016/j.anihpb.2004.03.007,
  https://www.numdam.org/article/AIHPB_2005__41_4_767_0.pdf, p.768: "If all
  the edges are declared to be negative, then this Markov process is called the
  anti-voter model. The anti-voter model on finite graphs was investigated by
  Donnelly and Welsh in [1]." Prop. 1.1 (pp.768–769): "The voter model on the
  signed graph G has a fixed state if and only if there are no unsatisfied
  cycles. In this case, there are precisely two fixed states." P. J. Donnelly
  and D. J. A. Welsh, "The antivoter problem: random 2-colourings of graphs",
  in *Graph Theory and Combinatorics* (Cambridge 1983), Academic Press, 1984,
  pp.133–144 (cited by Gantert et al. and Aldous). V. Marić, S. M. Giampaolo,
  D. Kuić, F. Franchini, "The frustration of being odd: how boundary conditions
  can destroy local order", *New J. Phys.* 22:083024 (2020),
  DOI 10.1088/1367-2630/aba064, fetched text: "while for loops with an even
  number of sites the lowest energy state is doubly degenerate (given by the
  two types of Neel orders), with frustration the degeneracy becomes extensive
  because the defect can be placed on any bond of the ring." S. Redner and
  P. L. Krapivsky, "Slow coarsening in an Ising chain with competing
  interactions", *J. Phys. A* 31:9229–9240 (1998), author PDF
  https://sites.santafe.edu/~redner/pubs/pdf/ising.pdf, discusses zero-
  temperature antiferromagnetic/competing Ising chain order and defect
  coarsening.
  *Relation and novelty qualification:* our `XX-stay` pair-split rule is a
  two-site symmetric variant of anti-voter/zero-temperature anti-alignment
  dynamics, not the same update as Aldous's one-site antivoter. Alternating
  absorbing states on even rings/bipartite graphs, checkerboard stationary
  selection, odd-cycle frustration with a wandering defect, and the complete-
  graph birth-death count chain are **established prior phenomena**. We claim
  only the Lane A exact-semantics framing, G36 search, four-layer symmetry
  accounting, controls and measures; we do not claim discovery of anti-
  ferromagnetic/anti-voter order. Our exact T5 derivation and finite-n checks
  are a replication/repackaging of known physics in an anonymously homogeneous
  event language.

* **Finite-system spontaneous symmetry breaking.** J. D. Fraser, "Spontaneous
  Symmetry Breaking in Finite Systems", *Philosophy of Science* 83(4):585–605
  (2016), DOI 10.1086/687263; author PDF
  https://eprints.whiterose.ac.uk/id/eprint/92103/7/Spontaneous%20Symmetry%20Breaking%20in%20Finite%20Systems.pdf.
  Quotes: p.593–594: "if a system's equilibrium state is unique it must be
  invariant under the same transformations as its Hamiltonian. This means that
  the expected values of macroscopic observables must be consistent with these
  symmetries; the expected magnetization of a finite Ising model, for instance,
  is always zero no matter how large the lattice is"; p.594–596: a finite
  system can "exhibit asymmetric states over very long time periods" and `P(m)` "can
  have maxima at positive and negative `m`"; pp.600–603 distinguish explicit
  symmetry breaking (asymmetric perturbations/dynamics) from the spontaneous
  part. D. Wallace, "Spontaneous Symmetry Breaking in Finite Quantum Systems: a
  decoherent-histories approach", arXiv:1808.09547 (2018), abstract: finite
  SSB should be understood "in terms of the approximate decoupling of the
  system's state space into dynamically-isolated sectors, related by a symmetry
  transformation". *Relation:* T1 is the
  elementary finite Markov analogue of the symmetry of the finite equilibrium
  distribution; our four-layer distinction operationalizes Fraser's split
  between symmetric distribution and long-lived asymmetric realizations. We
  claim no new philosophy-of-physics thesis.

* **Cyclic dominance and space.** T. Reichenbach, M. Mobilia, E. Frey,
  "Mobility promotes and jeopardizes biodiversity in rock–paper–scissors games",
  *Nature* 448:1046–1049 (2007), DOI 10.1038/nature06095; author PDF
  https://epub.ub.uni-muenchen.de/19038/1/Frey_19038.pdf, abstract/introduction:
  "When mobility exceeds a certain value, biodiversity is jeopardized and lost.
  In contrast, below this critical threshold all subpopulations coexist and an
  entanglement of travelling spiral waves forms in the course of time." *Relation:* prior art for
  spatial structure changing coexistence; our ternary probe is only n=4,5 and
  absorbs to consensus on both ring and complete graphs; we do not claim to
  reproduce the spatial-lattice/mobility phase diagram.

* **Autocatalytic sets / organizational closure (motivation for higher lanes).**
  W. Hordijk and M. Steel, "Detecting autocatalytic, self-sustaining sets in
  chemical reaction systems", *J. Theor. Biol.* 227(4):451–461 (2004),
  DOI 10.1016/j.jtbi.2003.11.020; and W. Hordijk and M. Steel, "Autocatalytic
  sets and boundaries", *J. Syst. Chem.* 6:1 (2015),
  DOI 10.1186/s13322-014-0006-2, PMC4333308. Primary quote (PMC4333308, section
  "Autocatalytic sets"): an autocatalytic (RAF) set is a subset `R′⊆R` such
  that each reaction is "catalyzed by at least one molecule type involved in
  R′" (RA) and all reactants "can be created from the food set F by using a
  series of reactions only from R′ itself" (F). *Relation:* motivates levels
  5–6 and boundary generation; our pair-state prototype has no reaction
  network/boundary and does not realize RAF closure or repair with decay.
  No claim of achieving autopoiesis/RAF organization.

* **Behavior-driven structure discovery.** A. Rupe and J. P. Crutchfield,
  "Local Causal States and Discrete Coherent Structures", arXiv:1801.00515
  (2018), abstract/HTML: "The approach is behavior-driven in the sense that it
  does not rely on directly analyzing spatiotemporal equations of motion,
  rather it considers only the spatiotemporal fields a system generates. As
  such, it offers an unsupervised approach to discover and describe coherent
  structures." *Relation:* motivation for using component history partitions
  rather than target-site counts; our behavioral partition entropy/ARI is a
  cruder exploratory summary, not a local-causal-state construction or a claim
  of equivalence.

* **Homogeneous morphogenesis (neighboring continuous theory).** A. M. Turing,
  "The chemical basis of morphogenesis", *Phil. Trans. R. Soc. B* 237(641):37–72
  (1952), DOI 10.1098/rstb.1952.0012; abstract: "Such a system, although it may
  originally be quite homogeneous, may later develop a pattern or structure
  owing to an instability of the homogeneous equilibrium." *Relation:* the
  classical continuous reaction-diffusion symmetry-breaking setting; requires
  supplied continuous fields/diffusion, so it is not our discrete exact model
  and we make no novelty claim against it.

**Novelty/prior-art summary.** The field's prior art already contains
anonymous pairwise protocols, randomized symmetry breaking in anonymous rings,
anti-voter/antiferromagnetic alternating order and odd-ring frustration, finite
distribution symmetry, RAF closure, and behavior-driven coherent structures.
Our defensible contribution in this initial prototype is the **Lane A
exact-semantics workspace**: an explicit four-layer symmetry accounting for
finite homogeneous pair-event universes, T1–T6, the exhaustive G36 structural
search, and the matched controls/operational profiles that separate
spontaneous patterned order from supplied geometry, state/label bias, seeding,
scheduling asymmetry, static freezing, and noise.

---

## 6. Boundary results, failures, and honest limitations

1. **No distribution-level finite spontaneous symmetry breaking (T1).** In any
   finite homogeneous symmetric world with invariant initial distribution, the
   ensemble remains symmetric for all t. This is exact and cannot be evaded by
   larger finite n; it is a boundary on Level 3/4 claims, not a failure of the
   search. Realization-level asymmetry is abundant and can be long-lived.
2. **No geometry on the complete graph (T4).** Full site symmetry forces
   `spatial_order=0` for every state; complete-graph heterogeneity is count/
   coexistence fluctuation, not spatial organization. Ring spatial order is
   purchased by supplying `E = C_n` (vertex-transitive geometry); it is not
   generated. This is a Lane A boundary, not evidence for emergent dimension.
3. **Deterministic equivariant pair kernels cannot locally split an equal pair
   (T2).** Local stochastic symmetry breaking is a genuine ingredient for the
   alternating pattern; deterministic `FF-stay` from all-0 reaches active
   domains with *negative* mean spatial order and does not reach alternation.
   However, local randomness alone is not sufficient for organization: pure
   reset noise maximizes composition/partition entropy with no structure.
4. **Minimality of the achieved organization.** `XX-stay` on rings reaches a
   recurrent alternating set (even) or a wandering one-defect set (odd), and
   returns to that set under single-site perturbations. This is **state-level
   order and repair**, not Level 5 self-maintenance with structural decay:
   there is no component-role memory (roles are just local states/positions),
   no boundary, no self-generated connectivity, no new transformations enabled
   by the pattern, and no unbounded/cumulative development (Levels 6–7 absent).
   On the complete graph the same rule gives only noisy coexistence.
5. **Control degeneracies.** High `H_Q` occurs in noise and in frozen seeded
   patterns; behavioral partition entropy is highest in pure noise; ARI=1 for
   trivial static partitions. Any single scalar would mistake these for
   organization. The profile+reachability+repair+noise-response comparison is
   necessary, and even it is only a candidate operational diagnostic.
6. **Scope limits.** G36 is a finite structural binary family with fair split
   coins; it does not exhaust all pair kernels, larger alphabets, memory,
   multi-site events, dynamic connectivity, or asynchronous stochastic
   schedules other than uniform. Exact classification is n≤10 on rings and
   `K_n` n≤8; T5's absorption proof is sketched with exact exhaustive checks,
   not fully Lean-formalized. Behavioral partition results are Monte Carlo
   estimates, not exact distributions. No Lean formalization or independent
   reproduction is included in this team's artifact.
7. **Redirection.** The lane's next work should (a) add decay and structural
   repair closure without instantaneous cycles, (b) give components local
   memory/history so differentiated roles can persist and be tested
   interventionally, (c) search dynamic/generated connectivity rather than
   supplied `E`, (d) study fair adversarial vs uniform schedules (Lane B) and
   causal-equivalence classes of histories, and (e) build an asymptotic family
   with a nontrivial threshold rather than refining one small ring.

---

## 7. Reproducibility and changed files

Commands run from `experiments/spontaneous_organization/lanes/a_homogeneous/`:

```bash
python3 prototype_search.py          # 36 rules; writes data/search_results.json, data/scaling_results.json
python3 experiments.py               # writes data/experiment_results.json
python3 -m pytest tests/test_a_homogeneous.py -q   # 11 passed
```

All writes are confined to
`experiments/spontaneous_organization/lanes/a_homogeneous/` and this note
(`notes/spontaneous_organization/programs/A_homogeneous_team1.md`). No root
claims/frozen trees were edited; nothing was staged. The prior working-tree
changes in unrelated `experiments/autonomous_organization/` and
`notes/autonomous_organization/` files were already present and were not
touched.
