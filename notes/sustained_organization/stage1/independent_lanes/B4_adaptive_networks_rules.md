# B4 — Adaptive networks, asynchronous events, and local rule dialects (Stage 1)

Independent lane. **Question:** can a local-rule system (deterministic or asynchronous), a shared-resource
ledger, and a damage/repair loop be defined without smuggling in an ontology (agent, resource, repair) that
the observables do not license?

Status labels follow the canonical context: `proved`, `numerically supported`, `conjectural`, `refuted`.
Stage 1 is a **design and protocol** lane: claims below are either definitional (`proved`),
construction-level (`proved` by explicit construction), or named targets for exact finite simulation. No
evidence is claimed that has not been generated.

---

## 1. Design space: what a "local rule" is here

A finite system on `N` cells, alphabet `Σ` (start `Σ = {0,1}`), neighborhood `Nbr(i) ⊂ {0,…,N-1}` of radius
`r`, update table `f : Σ^{2r+1} → Σ`.

- **Synchronous (deterministic):** the calibration family, `f_r(l,c,h)` bit indexing as in the context;
  rules 90 / 102 / 170 are the reference anchors.
- **Asynchronous (deterministic schedule):** ordered or random-sequential sweep; the schedule is part of
  the protocol and is reported, never hidden.
- **Stochastic local rule:** transition probabilities in `Q ∩ [0,1]`; for small `N` the whole system is an
  exact rational Markov matrix.
- **Adaptive rule:** each cell carries `(state, rule_id)`, `rule_id ∈ {0,…,R-1}`; an event may rewrite
  `rule_id`. Per-cell state space is `|Σ|·R`.
- **Adaptive network:** fixed vertex set `V`, edge set `E_t ⊂ V×V` updated by the same local events. The
  graph is a derived object; the primitive datum is the spacetime history `H` of states, rule ids, edges,
  and an event ledger `L`.

**Diversity requirement.** Enumerate rules, then quotient by equivalences that preserve all analogue
observables: (1) global permutation of `Σ` (not just complement), (2) left–right reflection of the
neighborhood, (3) relabeling of the `rule_id` vocabulary. Claim (proved, combinatorial): the quotient is
finite and explicitly computable for `r = 1, |Σ| = 2` (the 256 elementary rules under reflection + complement
is the standard small case); the enumeration extends to asynchronous and adaptive variants because those add
schedule and rule-id coordinates, not unbounded structure. Explicitly **out of scope**: continuous time,
unbounded state, infinite neighborhood, or any claim that the enumeration is "the space of organizations".

## 2. Event vocabulary (encounter / damage / repair / resource / higher-order)

Events are typed records `(t, site_set, type, payload)` in a ledger `L`:

- **encounter** — pairwise interaction at an edge: `payload = (rule_id, inputs, output)`.
- **damage** — a cell enters a distinguished state `⊥` (not necessarily "bad").
- **repair** — a cell leaves `⊥` by copying a neighbor's non-`⊥` value.
- **shared resource** — finite token pool `k_t`; a consuming event decrements `k_t`; accounted in integers.
- **higher-order event** — one event with `|site_set| ≥ 3` (a `k`-way interaction evaluated atomically).

These are **record types, not explanations**. Damage and repair are transitions relative to a declared
distinguished symbol `⊥`; without a declared `⊥`, "repair" is an artifact of symbol choice.

## 3. Observables without prescribed ontology

An observable is a function `O(H)` of the full history computable by an external protocol that sees only `H`
or a declared observation alphabet (per-cell state traces, ledger `L`, or both):

| name | definition on `H` | notes |
|---|---|---|
| encounter rate | `#{pairwise events}/T` | schedule-dependent |
| event composition | histogram of `type` in `L` | ratios only, no valence |
| damage-repair cycle | counts of transitions into / out of `⊥` | needs declared `⊥` |
| entry persistence | dwell-time distribution in `⊥` | exact from `H` |
| resource curve | `k_0 − k_t` vs event count | deterministic given ledger |
| higher-order fraction | `#{higher-order}/#{all events}` | changed by event splitting |
| higher-order coincidence | fraction of `t` with `≥ 3` cells sharing state | state-only, schedule-free |
| interaction spectrum | distribution of `|site_set|` | fails to separate cascade from atomic |

**Rule of evidence:** an observable must come with (i) an estimator, (ii) an exact distribution or variance
for the finite `N` used, and (iii) whether it is invariant under the §1 equivalence moves. Observables that
presuppose valence ("damage is bad", "repair is good") are excluded as targets; the chip a cell carries is
just a symbol.

## 4. Exact finite simulation protocols

All are small enough to run exactly (integers or rationals):

- **P1 — sync elementary:** `|Σ| = 2, r = 1, N ∈ {3,6,9}`, `t = N`; GF(2) bit arithmetic; overlaps the ring
  atlas and reference lanes. No floats.
- **P2 — async sequential:** same rules, random-sequential update with a declared seed list; for `N = 3,4`,
  enumerate the **full transition matrix** in `Q` over `Σ^N`.
- **P3 — adaptive rule-id:** `N = 4, |Σ| = 2, R = 2`; per-cell 4 values, total state space `4^4 = 256`;
  exact rational transitions give exact stationary distribution and cycle structure, not simulation.
- **P4 — resource ledger:** pool `k_0`, one token per consuming event; the token curve is deterministic
  given the ledger. Charge the ledger itself as a cost coordinate (it is storage); do not call it "energy".
- **P5 — damage/repair chain:** `N = 3,4`, `⊥ = 0`, neighbor-copy at rational rate `q`, reset-to-`⊥` at
  rational rate `p`; the `2^N`-state chain is exactly solvable, dwell-time observables exact.
- **P6 — non-identifiability check (§5):** exact enumeration over histories up to `T ≤ 8` of the observable
  vector, plus the minimal distinguishing intervention.

Every protocol records `N, t, seed/manifest hash, arithmetic (integer/rational), schedule model, observable
vector, recomputation script`; a protocol with a missing field is not reported. No numerical SVD in this lane.

## 5. Non-identifiability and alternative explanations

1. **Structure vs schedule.** A synchronously structured rule and a badly ordered asynchronous sweep can
   produce the same encounter-rate and event-composition observables. Claim (proved, definitional): no
   state-only observable of `H` separates them unless the schedule is recorded as data.
2. **Adaptation vs exogenous drift.** An adaptive rule flipping `rule_id` is observationally identical to a
   non-adaptive rule with an externally time-varying table when `rule_id` is never printed to the ledger.
   Claim (proved, construction): printing `rule_id` removes the ambiguity; "adaptation" is a claim about
   which channel is observed, not a primitive.
3. **Atomic higher-order event vs fast pairwise cascade** (central). Claim (proved, construction): any
   `k`-way interaction at one cell is replaceable by a chain of `k−1` pairwise events through `k−2` internal
   hidden cells with identical pairwise-observable marginals at every time; the constructions differ only if
   the observer (a) measures total event count / ledger, or (b) intervenes to determine a hidden cell.
   Consequence: "higher-order organization" inferred from pairwise marginals alone is **not identifiable**
   and stays `conjectural` until a ledger- or intervention-based discriminator is run.
4. **Shared resource vs hidden reservoir.** If only consumption events are seen and not `k_t`, a finite pool
   is indistinguishable from an infinite reservoir over any finite horizon: matching the first `T`
   consumption counts is always achievable with enough hidden capacity. This is the canonical
   "price inequality is not a protocol" warning in miniature.
5. **Symbol relabeling vs real transition.** A permutation of `Σ` swapping `⊥` and `0` preserves the whole
   transition graph structure while turning "damage" into "background"; repair observables are contingent on
   the declared distinguished symbol.

Each equivalence is not a paradox: the *measurement protocol* (observed, intervened, paid for) selects the
ontology. State the protocol first, then the observation, never the reverse.

## 6. Findings

- **F1 (proved, construction):** the hidden-latency replacement of §5.3 exists for every `k ≥ 3`; higher-order
  events are never identifiable from pairwise marginals.
- **F2 (proved, definitional):** event splitting (one `k`-way event vs a cascade) changes the higher-order
  fraction and event composition while leaving state-occupancy observables untouched; the two families are
  algebraically independent on the generated rule class.
- **F3 (conjectural, to check exactly in P3):** for `N = 4, R = 2`, adaptive rule-id systems have strictly
  larger reachable support than fixed-rule systems and stationary mass splits across rule-id strata.
  Small-case only; not an exponent claim.
- **F4 (proved, arithmetic):** for P4 the consumption curve is deterministic given the ledger, so it cannot
  be an independent predictor of organization; that use is a decorative metric and is stopped here.
- **F5 (numerically supported only after P6):** the constructions of §5.3–5.4 hold as exact identities on
  finite histories; the "minimal discriminator" is the smallest intervention set separating them.

## 7. Surprises (hypotheses, not results)

- "Repair" looks like a positive signal, but `⊥`-relabeling (§5.5) erases the sign; naive repair-count
  correlations are expected to be relabeling artifacts.
- The resource ledger may be the strongest discriminator in the lane: it is a paid, discrete coordinate the
  hidden-cascade construction cannot hide in without changing event count. Whether it becomes a price
  inequality (not a protocol) is open.
- The higher-order fraction looks like the obvious detector but is exactly the quantity changed by event
  splitting (§5.2), so it is the least trustworthy observable unless the event vocabulary is fixed first.

## 8. Open questions

1. Is there an observable surviving all five equivalences of §5 at once (relabeling, event splitting,
   hidden latency, hidden reservoir, schedule relabeling)? If not, that is the precise obstruction.
2. Does the minimal intervention set for §5.3 grow with `k` (e.g. `k−1` probes), and is that a cost or an
   identifiability statement?
3. Does adaptive rule-id support (F3) always strictly exceed fixed-rule support, or is there a regime where
   the rule-id coordinate is inert?
4. Can damage/repair be phrased as a causal-quotient question (strictly less memory than full state
   retention) instead of a metric, connecting this lane to the open spacetime-transducer target?
5. Which observables are invariant under scaled ring constructions (cf. `t = 2^k, N = 3t`) instead of being
   size-dependent fits?
6. Should the adaptive-network graph `E_t` be treated as state (charged in the ledger) or as a derived
   object? Its treatment changes the information ledger and hence P3.

## Next step

Run P2/P3/P5 exactly at the smallest sizes and emit the observable table; then implement the §5.3
hidden-cascade construction and search, by exact enumeration over short histories, for the minimal
intervention discriminator. Report a finite equivalence-class table with labels, not a narrative.
