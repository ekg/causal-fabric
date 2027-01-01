# Lane B Team 1 — Informational Cost of Scheduling: Exact Path6/Cycle6 Prototype

Program: Spontaneous, Self-Maintaining Organization (Lane B, team 1).
Read-only inputs: `AGENTS.md`, `DIRECTION.md` (in full), `SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
`notes/spontaneous_organization/orientation.md`, and the Autonomous Organization Stage 1
discoveries/artifacts under `notes/autonomous_organization/dialectic/stage1/` and
`experiments/autonomous_organization/dialectic/stage1/`.
All generated artifacts are additive under
`experiments/spontaneous_organization/lanes/b_scheduling/` and
`notes/spontaneous_organization/programs/B_scheduling_team1.md`.

## Orientation record (AGENTS.md / DIRECTION.md)

1. **Conceptual question from `DIRECTION.md`.** Sustained, generative organization must be
   separated from behavior obtainable only once or only under privileged external guidance.
   This lane asks how much *scheduler information* is needed to produce an organized target
   from a local asynchronous world, and whether rarity, intervention cost, selection bias and
   fairness determine one another. The relevant `DIRECTION.md` questions are the conditions
   under which organization persists/is robust under interventions, what is supplied versus
   recoverable/intrinsic, and how to distinguish existential reachability from typical or
   fair-schedule behavior.
2. **Alternatives, competing formulations, assumptions.** Apparent endogenous organization
   may be supplied by scheduler choice, a favorable history, a baseline distribution over
   histories, a privileged topology, or a coarse scalar goal probability. We compare:
   uniform over fixed-length/terminal histories (`P_UH`), uniform over enabled events (`P_UE`),
   uniform over enabled sites (`P_US`), local continuous-time stochastic clocks (whose
   embedded jump chains are `P_UE` or `P_US`), uniform over Mazurkiewicz trace classes
   (`P_UC`), and adversarial weak/strong/Gouda fairness. We assume finite deterministic
   one-site-write local-event semantics with **declared** read/write independence, declared
   action set (disruption-free or full), fixed finite horizons or terminal histories, and
   supplied path6/cycle6 calibration graphs. No global clock, metric, spatial lattice or
   physical geometry is assumed; path/cycle are explicitly calibration worlds only.
3. **What counts as advance, boundary or failure.** Advance: an exact general inequality
   relating scheduler self-information/KL control cost to organization rarity; exact
   distinctions among baselines; a boundary showing scalar organization probability does not
   identify causal-history weighting; explicit fairness counterexamples; and a quantified
   sandwich showing where the finite multiplicity gap sits. Boundary: exact values showing
   where natural policies coincide (`P_UE=P_US` disruption-free) and where they diverge
   (disruption enabled), where uniform histories/events/traces coincide numerically by
   coincidence versus differ in law, and where fairness fails. Failure: silently treating
   linearizations as distinct causal histories, treating a baseline as intrinsic, encoding
   the goal in the local rules, or turning counts/tests into progress on the central question.
4. **Avoiding count/checklist progress.** Theorem/test counts, probe counts and certificates
   are verification scaffolding only. The conceptual content pursued here is: (i) scheduler
   information is necessarily baseline-relative; (ii) a general selection-information lower
   bound exists, with a multiplicity correction; (iii) fairness assumptions alone do not
   remove the need for productive/closure conditions; (iv) coarse organization probability
   can hide large differences in the distribution over causal histories/linearizations.
5. **Unresolved and possible redirection.** This lane does not establish a scaling law or
   asymptotic theorem; it supplies exact finite calibration and a conjecture about when
   rarity dominates multiplicity. It does not remove supplied path/cycle topology or design
   a homogeneous world without hand-chosen rules (Lane A/C). It does not treat infinite
   horizons in the disruption-enabled chain, nor repair/maintenance closure (Lane C), nor
   cumulative unbounded organization (Lane E). Findings redirect toward: scheduler-information
   accounting on rootless/law-symmetric worlds; whether local stochastic rates (site vs event
   clocks) are derivable rather than supplied; and how productive fairness/closure should be
   defined for self-maintaining organization.

## Definitions and exact-arithmetic convention

Let `W=(S,E,En,delta)` be a finite local-event world from its initial state `s0`, with action
set `A` (either the 24 disruption-free actions `nucleate/grow/role/catalyze` or all 30 actions
including the six `disrupt` events). For a legal word `w=e_1...e_n` let `s_i` be the state
after `i` events and

```
b_i(w) = |{e in A : e is enabled at s_{i-1}}|,
b(w)   = prod_{i=1..n} b_i(w),       I(w) = log2 b(w) bits.
```

* **P_UE (uniform enabled events):** at each step choose uniformly among the `b_i` enabled
  events in `A`; `P_UE(w)=1/b(w)`.
* **P_US (uniform enabled sites):** choose uniformly among sites having at least one enabled
  event in `A`, then uniformly among enabled events at that site.
* **P_UH (uniform histories):** each legal fixed-length word (or each maximal terminal word)
  has equal weight `1/|H|`.
* **P_UC (uniform causal equivalence classes):** each Mazurkiewicz trace class has equal
  weight `1/#classes`.
* **Trace equivalence / causal equivalence:** two legal words are equivalent iff connected by
  adjacent swaps of independent event occurrences, where independence is static read/write
  independence: `write(a)!=write(b)`, `write(a) not in reads(b)`, `write(b) not in reads(a)`.
  Each class is a set of linearizations of one causal history. A trace-class count is not a
  linearization count.
* **Local stochastic dynamics:** independent `Exp(1)` clocks on enabled events give embedded
  jump chain `P_UE`; independent `Exp(1)` clocks on active sites (then uniform event type at
  the ringing site) give embedded chain `P_US`. Holding times do not change embedded
  reachability probabilities.
* **Rarity:** `p = P(G)` for organization event `G` (final goal or ever-hit, explicitly
  labelled).
* **Selection bias (conditioning cost):** minimum KL divergence from baseline `P0` to a
  distribution supported on `G` is `log2(1/P0(G))`, attained by `P0(.|G)`. We also report
  exact likelihood ratios of goal probabilities and exact word-level/trace-class
  total-variation (TV) distances between baselines.
* **Intervention cost (forcing number):** minimum number of steps at which a controller must
  choose the enabled action to guarantee reaching `G` within horizon `T` against an
  adversarial environment that chooses any enabled action at uncontrolled steps. This is an
  exact finite-horizon game DP.
* **Plan self-information `c`:** minimum `I(w)` over goal histories `w`, i.e.
  `c = log2(min_goal b(w))`; relative to the `P_UE` baseline.

All probabilities are exact `fractions.Fraction`; products are exact integers. Floats appear
only in fields named `*approx*` (base-2 logarithms for display). Exact rational inequalities
certify the logarithmic bounds. The implementation is in `scheduler_info.py`; the driver is
`run_prototype.py`; raw machine-readable output is `data/results.json` and
`data/fairness_walks.json`.

## Exact results

### Calibration reproduction

The Stage-1 disruption-free counts are reproduced exactly from the intact initial state
`(RAW,VAC,RAW,VAC,VAC,VAC)`:

| graph | length-5 words | goal words | length-6 words | goal words | goal endpoints n=5 | goal endpoints n=6 |
|---|---:|---:|---:|---:|---:|---:|
| path6 | 80 | 10 | 160 | 35 | 4 | 7 |
| cycle6 | 256 | 26 | 624 | 212 | 9 | 11 |

All 160/624 disruption-free length-6 words are terminal (no enabled non-disrupt action);
no length-5 word is terminal. Therefore the terminal disruption-free histories are exactly
the length-6 words: path 35/160 goal, 125 non-goal; cycle 212/624 goal, 412 non-goal. `G` is
absorbing/monotone under disruption-free actions (checked for every enabled extension), so
ever-hit = final for these actions. With disruptions enabled, ever-hit and final differ at
length 6.

### Disruption-free fixed-length and terminal rarities

Exact fractions; `P_UC` is goal trace classes / all trace classes.

| graph,n | words | goal | P_UH | P_UE | P_US | P_UC | trace classes | goal classes | classes varying I |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| path,5 | 80 | 10 | 1/8 | 1/8 | 1/8 | 1/8 | 32 | 4 | 16/32 |
| path,6 | 160 | 35 | 7/32 | 7/32 | 7/32 | 7/32 | 32 | 7 | 32/32 |
| cycle,5 | 256 | 26 | 13/128 | 13/128 | 13/128 | 9/80 | 80 | 9 | 0/80 |
| cycle,6 | 624 | 212 | 53/156 | 11/32 | 11/32 | 63/184 | 184 | 63 | 0/184 |

Key observations:

* `P_UE` and `P_US` coincide **per word** on every disruption-free history in these worlds
  (verified exhaustively), so local event-clock and site-clock dynamics have identical
  embedded organization probabilities here. This is a boundary of these calibration worlds,
  not a general theorem.
* Path6 n=5/n=6: all three natural rarities coincide numerically (`1/8` and `7/32`), but
  the distributions over histories do **not** coincide: word-level TV(`P_UE`,`P_UH`) is
  `7/20` at both lengths; at n=5 trace-class TV(`P_UE`,`P_UC`) is `7/16`, while
  TV(`P_UH` words, `P_UC`) is `3/10`. The equality of goal probabilities is an arithmetic
  coincidence, not equality of scheduling measures.
* Cycle6 n=6: all four rarities differ: `53/156` (UH, ≈0.339744), `11/32` (UE/US, 0.34375),
  `63/184` (UC, ≈0.342391). Word-level TV(`P_UE`,`P_UH`) is `21/208`; trace-class
  TV(`P_UE`,`P_UC`) is `43/184`.
* Cycle6 n=5: all 256 words have the same branch product `256` (`I=8` bits), so
  `P_UE=P_UH` word-by-word (TV=0), while `P_UC=9/80` differs; class sizes are 32×4, 32×1,
  16×6, and TV(`P_UE`,`P_UC`)=`11/40`.

### Causal equivalence: linearizations versus trace classes

Trace classes under commutation of events at graph-distance ≥2 (and independent disrupts):

| graph,n | words | classes | class sizes | endpoints | goal classes | class↔endpoint bijection | varying I |
|---|---:|---:|---|---:|---:|---|---:|
| path,5 | 80 | 32 | 16×4, 16×1 | 32 | 4 | yes | 16 |
| path,6 | 160 | 32 | 32×5 | 32 | 7 | yes | 32 |
| cycle,5 | 256 | 80 | 32×4, 32×1, 16×6 | 80 | 9 | yes | 0 |
| cycle,6 | 624 | 184 | 80×4, 64×1, 40×6 | 32 | 63 | no | 0 |

All adjacent independent swaps used to form classes were checked exhaustively to be legal and
endpoint-preserving (`swap_checks`: path 96/256, cycle 384/960 at n=5/n=6).

* **Path6 n=5:** the 16 size-4 classes each have products `[32,64,128,256]` (I=5,6,7,8 bits).
  Their `P_UE` class mass is `1/32+1/64+1/128+1/256 = 15/256`; the 16 singleton classes have
  mass `1/256`. Uniform-over-classes assigns `1/32` each; uniform-over-words assigns `4/80`
  vs `1/80`. No linearization-uniform and trace-uniform baseline agree.
* **Path6 n=6:** every class has size 5 and `P_UE` class mass exactly `1/32`, so all
  class-mass TV distances are 0; yet `I` varies inside all 32 classes (example products
  `[64,128,256,512,512]`). The within-class measure still differs: word-level
  TV(`P_UE`,`P_UH`)=`7/20`.
* **Cycle6 n=6:** `I` is constant within each class (each class has product `512` or `768`),
  but classes are not in bijection with endpoints (184 classes, 32 endpoints) and `P_UE`
  assigns four different class masses: `1/128` (56 classes), `3/256` (16), `1/192` (48),
  `1/512` (64). Uniform class mass is `1/184`; TV(`P_UE`,`P_UC`)=`43/184`.
* Thus "number of histories" counts linearizations, not causal histories. The physically
  natural causal-class baseline is `P_UC`; `P_UH` and `P_UE` can favor classes in proportion
  to size or branch-product structure. There is no baseline-free scheduler information.

### Plan self-information and the exact sandwich

For terminal disruption-free histories:

| graph | p=P_UE(G) | N_G | min goal branch product b_min | c=log2 b_min | log2(1/p) (approx) | exact b_min·p | exact bounds 1≤b_min·p≤N_G |
|---|---:|---:|---:|---:|---:|---:|---|
| path6 | 7/32 | 35 | 64 | 6 bits | 2.192645 | 14 | 1≤14≤35 |
| cycle6 | 11/32 | 212 | 512 | 9 bits | 1.540568 | 176 | 1≤176≤212 |

At fixed length 5 disruption-free: path product 32, p=1/8, exact `b_min·p=4` with 1≤4≤10;
cycle product 256, p=13/128, exact `b_min·p=26=N_G` (upper equality). With all actions at
n=5: path min goal product 35840, p=433/2240000, `b_min·p=866/125` (1≤6.928≤10); cycle min
goal product 70000, p=13/35000, `b_min·p=26=N_G` (upper equality). The exact inequalities
certify the logarithmic theorem without floating point.

### Disruption-enabled policy comparison

Adding the six `disrupt` actions breaks the coincidence of natural baselines. `P_UH` counts
all enabled length-n words including no-op disrupts; `P_UE` picks uniformly among all enabled
events (so a no-op disrupt is one choice); `P_US` picks a site uniformly first (so sites with
several enabled events and VAC sites with only a no-op disrupt receive different mass).

| graph,n | legal words | hit-goal words | final-goal words | P_UH(hit) | P_UE(hit) | P_US(hit) |
|---|---:|---:|---:|---:|---:|---:|
| path,5 | 20942 | 10 | 10 | 5/10471 | 433/2240000 | 5/629856 |
| path,6 | 165233 | 275 | 225 | 275/165233 | 790967/1254400000 | 73/2834352 |
| cycle,5 | 22960 | 26 | 26 | 13/11480 | 13/35000 | 13/629856 |
| cycle,6 | 194861 | 836 | 706 | 836/194861 | 19829/14700000 | 773/11337408 |

At n=5 no disruption can occur before the 5-event goal (min goal length 5), so hit=final. At
n=6, goal can be reached and then disrupted, so hit > final (path 275 vs 225; cycle 836 vs
706). All three policies differ substantially: at path n=5,
TV(`P_UE`,`P_UH`)=`8029897/25140871` (≈0.3194),
TV(`P_UE`,`P_US`)=`203558102093/980184240000` (≈0.2077), and
TV(`P_US`,`P_UH`)=`4266085/9046944` (≈0.4716). At cycle n=5,
TV(`P_UE`,`P_UH`)=`1699/4802` (≈0.3538) and
TV(`P_UE`,`P_US`)=`205204899973/980184240000` (≈0.2094). Exact goal likelihood ratios:
path n=5 `P_UE/P_UH=4533943/11200000` and `P_UE/P_US=8522739/350000`; cycle n=5
`P_UE/P_UH=41/125` and `P_UE/P_US=78732/4375`. Site-uniform dynamics is far less likely to
organize than event-uniform dynamics in the presence of dissipation.

### Intervention cost

Exact forcing-game results (minimum controlled steps to guarantee goal within horizon):

| graph | growth-only T=5 | growth-only T=6 | full-actions T=5 | full-actions T=6 | shortest existential plan |
|---|---:|---:|---:|---:|---:|
| path6 | 3 (k=2 fails) | 3 | 5 (k=4 fails) | 5 | 5 events |
| cycle6 | 3 (k=2 fails) | 3 | 5 (k=4 fails) | 5 | 5 events |

The shortest existential plan is 5 events (`nucleate_1,grow_0,role_2,catalyze_3,role_4`).
Under growth-only adversarial environment, 3 controller interventions suffice (the
environment's growth moves are monotone and cannot undo structure; at k=3 the first move can
safely be left to the environment). With disruption enabled, 5 controller interventions are
required; the controller must select `nucleate_1` at the first step and cannot let the
environment choose `disrupt_*` during the productive construction. Plan self-information
relative to `P_UE` is a different quantity: terminal path6 needs at least 6 bits, cycle6 at
least 9 bits; all-action n=5 path needs `log2(35840)≈15.129` bits and cycle `log2(70000)≈16.095`
bits (exact products in JSON).

### Adversarial fairness

Full-action reachable state graphs: path6 983 states (25 goal states), cycle6 1217 states
(44 goal states). Restricted to non-goal reachable states, SCC sizes are:

* path6: recurrent non-goal SCCs of sizes `{706, 239, 8, 2, 1,1,1}` (plus transient singleton
  SCCs); the 706-state SCC contains 24 enabled events (no `nucleate` because no RAW survives)
  and satisfies the event-strong-fairness closed-walk condition.
* cycle6: recurrent non-goal SCCs of sizes `{690, 239,239, 2, 1,1,1}`; the 690-state SCC
  likewise satisfies event-strong fairness.

Exact fairness reservations:

* **Weak fairness (justice)** (continuously enabled beyond some point ⇒ scheduled infinitely
  often; Apt–Pnueli–Stavi 1984 p.68, citing Lehmann–Pnueli–Stavi 1981): avoiding thoroughly
  fair closed walks exist in both the 706/690-state SCC and the all-VAC SCC.
* **Strong fairness (event-indexed)** (enabled infinitely often ⇒ fired infinitely often; same
  source): the same two SCC classes satisfy the exact condition; e.g. explicit closed walks
  of length 306 (path, 100 visited states) and 246 (cycle, 91 visited states) fire all 24
  events enabled at their visited states, return to root, and never enter a goal state. They
  are reachable from the initial state by goal-avoiding prefixes of lengths 10 (path) and 6
  (cycle). Full walks and SHA-256 hashes are in `data/fairness_walks.json` / `results.json`.
* **Gouda transition strong fairness** (for every transition `(p,q)`, if `p` occurs infinitely
  often then `(p,q)` occurs infinitely often; Gouda 2001 pp.120–121): the 706/690-state SCCs
  fail this because some action from a recurrent non-goal state leads to a goal state. Only
  the trivial all-VAC singleton SCC survives. However, that trivial fair lasso is enough to
  defeat any fairness guarantee: from the intact initial state, prefix
  `disrupt_0,disrupt_2` reaches `[0,0,0,0,0,0]` in 2 steps without ever entering a goal
  state; the six `disrupt_i` no-op self-loops can then be scheduled round-robin forever.
  This run is weakly, strongly and Gouda-transition fair and never organizes.
* **Disruption-free:** every maximal run is finite (length 6), so infinite-run fairness is
  vacuous; non-goal terminal histories remain (125 path, 412 cycle), including the five
  all-scaffold path dead ends recorded by Stage 1. Fairness cannot exclude finite dead ends.

This matches the boundary in Gouda's Theorem 8: finite-state weak stabilization plus strong
fairness implies stabilization only if the target predicate `P` is closed under transitions.
Here organization `G` is not closed: `disrupt_i` can leave a goal state. Hence fairness alone
does not force organization; closure/productive fairness or scheduler information is needed.

## Theorem and conjecture relating scheduling information to organization

### Theorem 1 (Selection-information bound; exact, elementary)

Let `H` be a finite prefix-free set of legal histories over action set `A` from `s0` (e.g. all
length-n legal words or all terminal histories), so the uniform-enabled-event law satisfies
`sum_{w in H} P_UE(w)=1` with `P_UE(w)=2^{-I(w)}`. Let `G subset H` be the organization event
(of histories reaching the goal) and `p=P_UE(G)`. Let `P` be any scheduler distribution on
`H` with `P(G)=q`. Then

1. **Exact decomposition.** If `P` is supported on `G` (`q=1`),
   `D_KL(P || P_UE) = log2(1/p) + D_KL(P || P_UE(.|G))`.
   Hence `D_KL(P || P_UE) >= log2(1/p)`, with equality iff `P = P_UE(.|G)`.
2. **General q.** `D_KL(P || P_UE) >= d_2(q || p)`, where
   `d_2(q||p)=q log2(q/p)+(1-q)log2((1-q)/(1-p))`; so raising organization probability from
   `p` to `q` costs at least the binary relative-entropy `d_2(q||p)` bits.
3. **Expected self-information.** For `q=1`,
   `E_P[I(w)] = D_KL(P||P_UE) + H(P) >= log2(1/p) + H(P) >= log2(1/p)`.
4. **Deterministic plan.** For any single goal word `w*`,
   `I(w*) = log2 b(w*) >= log2(1/p)`, with equality iff `w*` is the unique positive-probability
   goal history (or carries all of `p`). Consequently, with
   `c = min_{w in G} I(w)`,
   `log2(1/p) <= c <= log2(1/p) + log2 N_G`, where `N_G = |G|`, because
   `p = sum_{w in G} 2^{-I(w)} <= N_G * 2^{-c}`. Equality in the upper bound holds iff every
   goal history has probability `2^{-c}` (all attain the minimum product).
5. **Control-cost reading.** For a Markov scheduler with per-state law `Q(.|s)` and baseline
   `U(.|s)=1/|En_A(s)|`, the chain rule gives
   `D_KL(P||P_UE) = E_P[sum_i D_KL(Q(.|s_i)||U(.|s_i))]`. This is the expected per-step KL
   control cost of Todorov (2006, eq. (4)): organization has an exact information cost relative
   to the baseline, not a free by-product of probability alone.
6. **Exact rational certification.** The bounds are equivalent to
   `b_min * p >= 1` and `b_min * p <= N_G` over rationals. The finite values above certify
   both exactly in every scenario.

Proof: (1) for `w in G`, `P_UE(w)=p P_UE(w|G)`, so
`sum P(w) log(P(w)/P_UE(w)) = log(1/p) + sum P(w) log(P(w)/P_UE(w|G))`.
(2) data processing for the binary partition `(G,H\G)` (or log-sum inequality).
(3) `D(P||P_UE)= -H(P)+E_P[I]`. (4) `p >= 2^{-I(w*)}` and the sum bound. (5) chain rule.
(6) algebraic restatement. No claim of novelty is made for the KL identity; it is standard
relative-entropy/data-processing control accounting, applied here to make the scheduling
question precise.

### Proposition 2 (Scalar rarity does not determine scheduler information)

The four baselines `P_UH`, `P_UE`, `P_US`, `P_UC` can agree or disagree at different levels,
so a single organization probability cannot identify the scheduling measure:

* path6 n=5: `P_UH(G)=P_UE(G)=P_US(G)=P_UC(G)=1/8`, yet word-level TV(`P_UE`,`P_UH`)=`7/20`
  and class-level TV(`P_UE`,`P_UC`)=`7/16`; a size-4 class has `P_UE` mass `15/256` versus
  uniform-class mass `1/32` and uniform-word mass `1/20`.
* path6 n=6: class masses coincide (`1/32` each) and all rarities are `7/32`, yet every class
  contains linearizations with different `I` (`[64,128,256,512,512]`) and
  TV(`P_UE`,`P_UH`)=`7/20` on histories.
* cycle6 n=6: `P_UE(G)=11/32`, `P_UH(G)=53/156`, `P_UC(G)=63/184`;
  `P_UE` class masses take four values; trace classes do not even biject to endpoints
  (184 classes, 32 endpoints).
* disruption-enabled n=5: `P_UE` vs `P_US` are far apart (TV ≈0.208 both graphs), and
  `P_US` puts far less mass on goal (`5/629856` vs `433/2240000` path; `13/629856` vs
  `13/35000` cycle).

The conceptual conclusion: scheduler information is relative to a declared baseline, and
causal-equivalence-aware accounting must specify whether histories, linearizations, trace
classes, enabled events or enabled sites are the unit of probability. Reporting only a
goal fraction or only a word count conflates distinct scheduling models.

### Proposition 3 (Fairness alone is insufficient here)

Exact witnesses above show all standard fairness conditions admit avoiding runs in this world:
the trivial 2-step prefix to all-VAC plus fair no-op disrupt loop (weak, strong and Gouda
fair); the 706/690-state non-goal recurrent SCCs with explicit event-strong-fair closed walks
of lengths 306/246; and finite non-goal terminals in the disruption-free world. This is a
boundary result for the seven-level map: level 4 (fair-schedule robustness) does not imply
level 3 or level 5 without additional closure/productive conditions.

### Conjecture (multiplicity versus rarity)

The exact sandwich `log2(1/p) <= c <= log2(1/p)+log2 N_G` leaves open whether the goal-history
multiplicity term `log2 N_G` is negligible asymptotically. **Conjecture.** For families of
one-site-write, bounded-read local asynchronous systems with organization rarity `p_n -> 0`,
if the large-deviation rate of `p_n` exceeds the topological entropy rate of goal histories,
then `log2 N_{G,n} = o(log2(1/p_n))` and `c_n / log2(1/p_n) -> 1`: asymptotically the
scheduling-information cost of organization is exactly its rarity, and multiplicity is a
lower-order correction. Conversely, if goal histories proliferate at a rate at least as large
as rarity decays, minimal plan information is dominated by combinatorial multiplicity
(`c_n ~ log2 N_{G,n}`), not rarity; the finite path6/cycle6 instances are pre-asymptotic and
show the gap is not negligible at n=6 (path: `c=6` bits vs lower bound `2.19` bits, upper
`7.32`; cycle: `c=9` vs `1.54`, upper `9.27`). Determining which regime generic local worlds
occupy is open; this conjecture is offered as a target for Lane F/E, not as an established
result.

## Prior art checked (primary sources inspected; no novelty overclaim)

* **E. Todorov (2006), "Linearly-solvable Markov decision problems," NIPS 19, pp. 1369–1376.**
  Primary PDF read: defines control cost as `r(i,u)=KL(p_i(u)||p_i(0))` in eq. (4), "the
  difference between the controlled and uncontrolled transition probabilities", with
  `r>=0`, `r=0` iff `u=0`. Used to identify our per-step scheduler KL cost. URL:
  https://proceedings.neurips.cc/paper/2006/file/d806ca13ca3449af72a1ea5aedbed26a-Paper.pdf
* **S. Chatterjee and P. Diaconis (2018), "The sample size required in importance
  sampling," Ann. Appl. Probab. 28(2):1099–1135, DOI 10.1214/17-AAP1326** (arXiv:1511.01437).
  Read abstract/theorem setup: sample size about `exp(D(nu||mu))` is necessary and sufficient
  for accurate importance sampling. Context for rarity ↔ KL exponential cost; our finite
  theorem is elementary and independent. URL: https://arxiv.org/abs/1511.01437
* **K. R. Apt, A. Pnueli, J. Stavi (1984), "Fair termination revisited—with delay,"
  Theoretical Computer Science 33(1):65–84, DOI 10.1016/0304-3975(84)90103-8.** Read p.68:
  fair execution means every transition enabled infinitely often is scheduled infinitely
  often; justice means continuously enabled beyond some point is scheduled infinitely often
  (citing Lehmann–Pnueli–Stavi 1981, ICALP, LNCS 115, pp.264–277, DOI
  10.1007/3-540-10843-2_22). Primary PDF: https://ir.cwi.nl/pub/10280/10280D.pdf
* **M. G. Gouda (2001), "The Theory of Weak Stabilization," WSS 2001, LNCS 2194, pp.114–123,
  DOI 10.1007/3-540-45438-1_8.** Read p.120: strong fairness definition ("for every
  transition (p,q), if state p occurs infinitely many times ... then transition (p,q) occurs
  infinitely many times") and Theorem 8 (finite-state weak stabilization + strong fairness ⇒
  stabilization; proof p.120–121). Used to state the closure hypothesis our goal violates.
* **Y. Yamauchi, S. Tixeuil, M. Yamashita (2012), "Probabilistic Stabilization under
  Probabilistic Schedulers," RIMS Kôkyûroku 1799:103–110.** Read pp.104–108: probabilistic
  scheduler definitions, weak/self/probabilistic stabilization, regularity condition,
  Theorem 3 p.108 (`tau*<∞` under oblivious central probabilistic schedulers). Context for
  adversarial probabilistic schedulers; our exact UE/US probabilities refine the
  distribution-dependent question. URL:
  https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/1799-17.pdf
* **V. Diekert (1990), "Combinatorial Rewriting on Traces," STACS 90, LNCS 415, pp.138–151**
  (inspected preprint pp.37–50, https://www.mat.univie.ac.at/~slc/s/sc22diekert.pdf). Read
  p.38: free partially commutative monoid `M = X*/{ab=ba | (a,b) in I}`; elements are traces
  (Mazurkiewicz 1977; Cartier–Foata 1969). Supplies the trace-equivalence definition; we use
  the declared read/write independence rather than deriving it.
* **L. Lamport (1978), "Time, Clocks, and the Ordering of Events in a Distributed System,"
  Communications of the ACM 21(7):558–565, DOI 10.1145/359545.359563.** Read pp.559–561:
  happens-before partial order, concurrent events, total ordering extends partial order, and
  "It is only the partial ordering which is uniquely determined by the system of events."
  Primary PDF: https://www.cs.purdue.edu/homes/bb/cs542-20Spr/readings/ds/clocks-lamport-78.pdf
* **M. P. Herlihy and J. M. Wing (1990), "Linearizability: A Correctness Condition for
  Concurrent Objects," ACM TOPLAS 12(3):463–492, DOI 10.1145/78969.78972.** Read pp.468–469:
  history, `<H` partial order, linearizable definition and "We call S a linearization of H."
  Used only for the linearization terminology and the distinction from causal equivalence;
  our trace classes are not Herlihy–Wing object linearizations.
* **P. Mendes, D. Henriques, E. Remy, J. Carneiro, P. T. Monteiro, C. Chaouiya (2018),
  "Estimating Attractor Reachability in Asynchronous Logical Models," Frontiers in Physiology
  9:1161, DOI 10.3389/fphys.2018.01161.** Read abstract/§2–3: asynchronous logical dynamics
  as finite Markov chain; reachability probability from first-step equations. Context for
  exact probability computations in asynchronous update systems; our trajectory built and
  exact fractions are self-contained.
* **A. Shreim, A. Berdahl, F. Greil, J. Davidsen, M. Paczuski (2010), "Attractor and Basin
  Entropies of Random Boolean Networks Under Asynchronous Stochastic Update,"
  arXiv:1003.2120.** Abstract only read: asynchronous stochastic update as probability
  evolution, basin entropy/finite attractors. Neighboring-field terminology check; no result
  imported.
* **Local prior-art records:** `notes/nstc_inaugural/stage2/prior_art/distributed_synthesis_partial_order.md`
  and `.../distributed_causality.md` record trace theory/event-structure/I/O-automata
  caveats already established in this repository (independence supplied, not derived;
  linearization counts are not partial orders). This lane's contribution is the exact
  baseline-relative information accounting and finite path6/cycle6 counterexamples, not the
  general semantic vocabulary.

## Reproduction and validation

```
cd experiments/spontaneous_organization/lanes/b_scheduling
python3 run_prototype.py
python3 -m pytest -q test_scheduler_info.py
```

`run_prototype.py` writes `data/results.json` and `data/fairness_walks.json`; tests assert
exact counts, fractions, trace-class decompositions, theorem inequalities, intervention-game
optima, SCC fairness classifications and exact replay of the nontrivial fair lasso walks.
Test count: 16 passed. Runtime on the development machine: `run_prototype.py` ≈9.7 s,
pytest ≈3.3 s.

## Residual risks and limitations

* Calibration scope only: path6/cycle6 intact state, hand-designed local rules; topology and
  read/write independence are supplied, not derived. No claim about homogeneous worlds or
  spontaneous organization without supplied structure.
* Finite horizons (n=5,6) and qualitative fairness; no exact infinite-horizon hitting
  probability for the disruption-enabled chain, only reachable-state/SCC classification and
  finite-horizon exact probabilities.
* `P_UE=P_US` per word in disruption-free worlds is a special coincidence; site/event clocks
  differ only once disrupt actions are included. General local stochastic rates require their
  own baseline declaration.
* Trace equivalence uses declared read/write conflict; changing read sets (e.g. richer node
  encodings, Stage 1 representation variant) changes which swaps count as independent, so
  class counts are representation-dependent.
* The KL/selection identity is standard information theory applied to this setting; novelty
  is not claimed. The asymptotic conjecture is open and untested beyond n=6.
* No Lean formalization was produced in this team; the theorem proof is elementary and all
  finite claims are reproducible by exact code, but independent formal verification remains
  future work.
* Fairness classification uses SCC-based exact closed-walk criteria with explicit definitions;
  "fairness" in the literature has multiple non-equivalent notions (event-indexed vs
  transition/Gouda), which we report separately rather than conflating.

## Protocol status

This lane is a calibration-only, single-agent, **unblinded** exact prototype using the
predefined Stage1 path6/cycle6 worlds; it makes no discovery-world or held-out claims.
`PROTOCOL_DEVIATION.md` records the explicit deviations from the shared three-role blinded
protocol (no preregistered blind run, no held-out split, no randomized-rule discovery
search, no SVG trajectory visualization, no Lean formalization). `prereg.json` is a
retrospective protocol record for reproducibility, `claims.tsv` separates calibration,
theorem, counterexample, refuted and open claims, and `evidence_record.md`/`manifest.json`
record hashes and commands. Negative examples covered: do-nothing all-VAC static persistence
(trivial fair lasso), extinction via `disrupt_0,disrupt_2`, supplied-structure calibration
world, planner-achievable low-probability organization (full-action `P_US` and `P_UE`
rarities), and cost-matched baseline controls across `P_UH/P_UE/P_US/P_UC`.
