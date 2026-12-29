# D2 — Noise, stasis, and generativity controls

Lane: D2 (independent lane, Stage 1). Task: adversarial definitions and exact counterexamples against
single-scalar persistence/generativity measures; then a multi-criteria partial order and a finite test atlas.

Evidence level: **proved by hand on the finite constructions written below; no code, no shell, no numerical
computation in this lane** (STRICT write-one-file guard). Where a statement about a standard quantity
(entropy rate, excess entropy, statistical complexity) is invoked, the witness world is finite and
deterministic, so the claim is exact; anything asymptotic is labelled **conjectural**.

Conventions borrowed from `context.md`: Boolean dynamics over GF(2) on a ring of `N` cells, rule number
`f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`. Rule 170 is the rotation `y_i = x_{i+1}`; rule 90 is
`y_i = x_{i-1} XOR x_{i+1}`; rule 102 is `y_i = x_i XOR x_{i+1}`.

Terminology. A **world** is `M = (X, T, A)`: finite configuration set `X`, update `T: X x (input) -> X`,
observer's admissible interventions and access `A`. Two configurations are **observationally distinct in
`M`** iff some admissible intervention produces distinguishable futures; a class count is an integer, and
its bit cost is `ceil(log2(max class count))` (the existing causal-state-quotient baseline, reused, not
replaced). `M ⊗ Q` is the direct product (disjoint union of configuration components evolving in parallel).

## 1. Target of the attack

`DIRECTION.md` cut direction 1 says: *"Avoid defining complex organization by a single scalar that rewards
static or endlessly noisy behavior."* We take this as an adequacy condition on any proposed measure
`s: Worlds -> R`:

- **S-1 (no stasis reward)** `s` must not rank a static world among the top.
- **S-2 (no noise reward)** `s` must not rank an endlessly noisy world among the top.
- **S-3 (no inert-scaffold reward)** appending an independent non-interacting component must not raise `s`
  for the organization criterion (noise-shelf invariance).
- **S-4 (representational invariance)** bijective re-coordination of observer coordinates, and harmless
  re-indexing, must leave `s` unchanged.

Named scalar families attacked below (each with an explicit defeating world): `A` = activity/entropy-rate;
`B` = retention information (persistent bit cost); `C` = visited-state support or orbit length;
`D` = excess entropy / statistical complexity (Crutchfield-type); `E` = reproduction/replication count;
`F` = resource integral (persistent-patch count, token count, stored work).

## 2. Adversarial worlds (each exact, each finite)

**W0 Static.** `X = GF(2)^N`, `T = id`. `A`: full read. Retention: maximal (all distinctions survive every
horizon). Generativity: none — every intervention's effect is already a distinction that existed before.
Defeats any scalar with weight only on persistence (`B` alone). Label: proved.

**W1 Periodic (rule 170 on ring `N`).** `y_i = x_{i+1}`. `T` is a permutation of order `N`; every orbit is a
closed cycle of length dividing `N`; entropy rate 0; retention maximal (invertible). Indistinguishable from
W0 by retention (`B`) alone. Defeats "persistence = high score" and shows `B` cannot even separate static
from moving bookkeeping. Label: proved.

**W1k Long boring cycle (gaming `C` and `D`).** Same rotation but with `N = 2^k` labelled cells, so orbit
length is `2^k`; equivalently a controlled counter of `k` bits cycling. Support size `2^k`, statistical
complexity `C_mu = log2(orbit length) = k`, excess entropy `= k` bits — arbitrarily large for a world that
creates nothing. Defeats `C` and `D` by increasing a parameter that has no operational content. Label:
proved (finite orbit counting).

**W2 Destroying dynamics (rule 90 or rule 102 on ring `N = 2^k`).**
`T_90 = S + S^{-1}`, `T_102 = I + S` over GF(2) with `S^N = I`. Binomial theorem in characteristic 2:
`T_90^{2^k} = S^{2^k} + S^{-2^k} = I + I = 0`, and `T_102^{2^k} = I + S^{2^k} = 0`. Both are **nilpotent**:
every initial distinction is annihilated within `2^k` steps. Activity is nonzero for a long transient while
retention collapses to one class. This is the exact "worlds in which change destroys all organized
structure" control of `DIRECTION.md`; it also defeats any activity-only scalar `A`. Label: proved.

**W3 Pure noise (non-injective shift with fresh input).** `X = GF(2)^N`,
`T(x, r) = (x_0, ..., x_{N-2}, r)` with `r` an independent fresh bit per step. After `N` steps the initial
configuration is unobservable: retention `= 0` classes beyond a single one, entropy rate `= 1` bit/step, no
intervention recovers the past. Maximal activity, zero organization. Defeats `A` outright. Label: proved.

**W3' Deterministic-reversibility obstruction.** Every deterministic bijection on finite `X` is injective, so
it never loses a distinction; every deterministic non-injection loses them. *Consequence (proved):* on a
finite deterministic world, `B` can only ever report "how long until forgetfulness", and **no deterministic
finite world is a noise world**. Noise must be specified as a channel (W3) or as a many-to-one stochastic
rule. This constrains how a test atlas may encode noise at all.

**W4 Trivial reproduction.** `X = GF(2)^{2N}` with two slots `(a, b)`, `T(a, b) = (a, a)`. One step produces
two identical copies, then stops (`T` is idempotent). Replication count `= 2`, retention of `a` is exact, and
zero new distinctions are produced: `T` is a copy map, not a generator. Defeats `E` (reproduction counts) and
is the finite witness that "making more copies" is `T^2 = T`, i.e. stasis after one step. Label: proved.

**W5 Resource hoarding.** Add to `W0` a protected inert class of cells with monotone counter
`c -> min(c + 1, K)`, non-interacting with the rest. The observer's distinguishable-class count and
generativity are unchanged, while every resource integral (`F`) increases. `W5` is also the concrete
counterexample to "persistent component count" and "shared resource occupancy" as generativity proxies.
Label: proved.

**W6 Noise shelf (the sharp one).** `M ⊗ Q`, where `Q` is an independent noise block (W3) or an independent
long cycle (W1k) whose contents the observer may read but which never couples to `M`. Then:
- `B(M ⊗ Q) = B(M)` (the noise block carries no recoverable distinction about `M`),
- any additive scalar `s(M ⊗ Q) = s(M) + s(Q)` grows without bound by choosing `Q`,
- any scalar monotone in activity must strictly increase under `M -> M ⊗ Q`, contradicting S-3.

## 3. No-free-scalar lemma (hand proof, finite)

**Lemma.** No scalar `s` on the class of worlds can simultaneously satisfy (i) additivity over direct
products, (ii) strict monotonicity in retained distinctions, (iii) strict monotonicity in activity or in
support/cycle length, and (iv) S-3 shelf invariance.
*Proof.* Choose `M0` static (W0) and `M1` generative with strictly more retained distinctions after
intervention (`s(M1) > s(M0)` by (ii); the witness is W0 vs a world that retains `M0` distinctions **and**
creates an intervention-decodable new one, e.g. W0 plus an addressable bit written by an intervention that
is never reset). Fix `Q_k = W1k` or noise block `W3` with support/activity `k`. By (iii) `s(M ⊗ Q_k)` is
unbounded in `k`, so for large `k`, `s(M0 ⊗ Q_k) > s(M1)`. By (iv), `s(M0 ⊗ Q_k) = s(M0)`. Hence
`s(M0) > s(M1)`, contradicting (ii). QED.
*Status:* proved for any candidate satisfying (i)–(iv) on the listed finite worlds. Weakening (iv) to
non-strictness or dropping (i) buys no escape: W1k's `k` is a free parameter, and the same diagonal
escalates through any fixed weighting. The point is not that a particular formula fails; it is that a
**total preorder** on worlds is the thing being rejected.

**Corollary (incomparability is forced).** Retention-first worlds (`W1`: maximal `B`, zero generativity) and
generativity-first worlds (an addressable-bit world that loses its old distinctions after a bounded horizon)
each dominate on one axis and tie on the others. A scalar must rank them; the operational task selects which
is wanted (durability/repair vs. open-ended creation), so the ordering must remain partial.

## 4. Specific gaming constructions for specific scalars

| Scalar | Gaming world | Mechanism |
|---|---|---|
| `A` activity / entropy rate | W3, W2 | fresh bits or nilpotent transient, retention 0 |
| `B` retention alone | W1, W4 | permutation and idempotent copy retain everything, create nothing |
| `C` support / orbit length | W1k | lengthen a boring cycle by `k` bits |
| `D` excess entropy / `C_mu` | W1k | `C_mu = log2(orbit) = k`, unbounded, zero generativity |
| `E` reproduction / copy count | W4 | `T^2 = T`; copies made once, no new distinctions |
| `F` resource integral | W5 | inert monotone counter; occupancy grows, distinctions static |
| `any additive` | W6 | append independent noise shelf; S-3 violated by construction |
| "novelty" = count of new outputs | W3 | iid output stream is new every step and usable for nothing |

Anti-gaming axiom forced by this table: **generativity must be defined by distinctions an observer can
decode in the future after an intervention**, i.e. by usable, recoverable novelty; and every stored
criterion must be **non-increasing under appending an independent component** (S-3).

## 5. Proposed multi-criteria partial order

Criteria are **certified finite quantities or Boolean predicates on `M`**, each with an exact witness:

- **C1 retention**: `ceil(log2(max observable class count over horizon h))` for stated `h` (existing
  causal-state baseline; integer, exact).
- **C2 repair**: Boolean+integer: does a specified damage map admit a bounded-cost repair restoring the
  functional role? Report minimal repair alphabet and whether repair needs an external scheduler.
- **C3 generativity**: number of **new intervention-decodable classes** (classes present after an
  intervention sequence that do not exist in the intervention-free closure), exact integer.
- **C4 interaction non-annihilation**: Boolean: after an encounter map merging two organizations, are both
  roles still decodable at some bounded cost?
- **C5 no hoarding**: whether the world's resource integral is *forced* by the decodable structure, or can
  be inflated by an inert component (W5 test) — a Boolean audit, reported separately, never summed.
- **C6 gaming audit**: invariance under bijective re-coordination, under re-indexing, and under the W6
  noise-shelf test; failure of any one **disqualifies** the criterion rather than lowering a score.

Order: `M ≽ M'` iff `M` is at least as large on **every** listed criterion and equal-or-better on the
Boolean audits; when two worlds trade axes, they are **incomparable by design** (Corollary §3). No criterion
enters with a weight. `W0` (W0 vs W1) scores `(C1 max, C2 yes, C3 0, C4 0)` so its defect is visible as a
coordinate, not hidden in a high score; `W3` scores `(C1 0, C3 0 by C6)`; `W2` scores `(C1 0, transient
activity discarded)`; `W4` scores `(C1 max, C3 0, E ignored)`; `W5` fails the C5 audit.

## 6. Exact test worlds for validation (report each criterion exactly)

| id | definition | C1 | C2 | C3 | note |
|---|---|---|---|---|---|
| TW-0 | `T = id` on `GF(2)^N` | max | yes | 0 | stasis control |
| TW-1 | rule 170 on ring `N` | max | yes | 0 | periodic persistence |
| TW-1k | rule 170, `N = 2^k` | max | yes | 0 | k-bit cycle; games `C`,`D` |
| TW-2 | rule 90, `N = 2^k` | 0 after `2^k` | no | 0 | nilpotent; games `A` |
| TW-2b | rule 102, `N = 2^k` | 0 after `2^k` | no | 0 | second nilpotent witness |
| TW-3 | shift + fresh bit `r` | 0 | no | 0 | pure noise; games `A` |
| TW-4 | `(a,b) -> (a,a)` | max | yes | 0 | trivial replication |
| TW-5 | `TW-0` + inert counter | max | yes | 0 | hoarding; fails C5 audit |
| TW-6 | `TW-0/2 ⊗` noise block | unchanged for stored criteria | — | 0 | shelf invariance test |
| TW-7 | addressable written bit never reset | max+1 | yes | 1 | minimal generative control |

TW-2/TW-2b nilpotency and TW-1's orbit structure are the only nontrivial arithmetic claimed; both are
one-line GF(2) binomial facts, so a checker can verify them by exhaustive enumeration for `N <= 8`.

## 7. Viability exclusion is a predicate, not a score, not a mechanism

Following `DIRECTION.md` ("Distinguish a logical exclusion or viability criterion from an actual
evolutionary mechanism"), define the viability filter as a **conjunction of predicates**, not a scalar rank:
`Viable(M)` iff `C1 > 0` at the relevant horizon **and** `C2` holds **and** `C3 > 0` **and** the `C5`/`C6`
audits pass. This excludes W0/W1 (no C3), W2/W3 (no C1), W4 (no C3), W5 (C5 audit). It does **not** select,
prefer, or assign probability to any world; no distribution over worlds is introduced and no resemblance to
this universe is used as a criterion. `TW-7` is the minimal world passing the filter; it is deliberately
uninteresting, showing the filter is a necessary condition only.

## 8. Connection to the DIRECTION.md requirement

`DIRECTION.md` names exactly two degenerate rewards — "static" and "endlessly noisy" — and this lane makes
both exact: **static** = TW-0/TW-1/TW-4 (max retention, zero generativity, `T^2 = T` or permutation), and
**endlessly noisy** = TW-3 and the nilpotent transients TW-2/TW-2b (activity with retention 0). The
no-free-scalar lemma is the formal form of the warning: any single scalar either rewards one of these or
must ignore shelf composition (S-3) and is then gameable by W5/W6. The partial order keeps both defects
visible as coordinates, so a review can point at the axis rather than argue about a number.
Also per `context.md`: no criterion here is offered as an independent predictor over the exact causal-state
quotient baseline; C1 *is* that baseline's integer, and C3 is defined against its classes.

## Findings

1. **Orthogonality of persistence and activity (proved).** On finite deterministic worlds, retention is
   injectivity: bijections retain everything (TW-0, TW-1, TW-4) and non-injections forget. Activity and
   retention therefore vary independently, so any criterion built from one cannot bound the other.
2. **Reversibility is a hard boundary.** No deterministic finite world can be a noise world; noise must be
   a channel (TW-3). Any test suite encoding "noise" as a deterministic CA rule is actually testing
   *nilpotent forgetting* (TW-2), which is a different control. This affects how the atlas is written.
3. **Nilpotency is exact and cheap to check.** Rules 90 and 102 on a ring of `N = 2^k` cells are nilpotent
   (`T^{2^k} = 0`), giving an exact "change destroys all organization" witness with no numerics.
4. **Statistical complexity is maximized by stasis-with-bookkeeping.** `C_mu = log2(orbit length)` makes
   TW-1k arbitrarily large while generativity is identically 0 (proved finite witness).
5. **Trivial reproduction is idempotent.** `(a,b)->(a,a)` is a finite witness that copy counting carries no
   generativity information.
6. **The noise shelf is the universal game.** For every additive scalar, `M -> M ⊗ Q` is a strictly
   improving move; S-3 is the single axiom that kills the whole class.
7. **A single scalar is impossible** on the listed axioms (Lemma §3), so a partial order plus Boolean audits
   is the only admissible structure among the options considered here.

## Surprises

- The strongest anti-scalar argument did not need exotic worlds: a pure permutation (TW-1) and a 1-step copy
  map (TW-4) already break the natural scalars, and the product `M ⊗ Q` breaks all additive ones at once.
- "More organization" and "more activity" cannot even be ordered on the same axis: TW-2 has activity for
  `2^k` steps and *ending* retention. Criteria monotone in activity rank a dying world above a static one.
- Reproduction, the textbook mark of generativity, is inert in finite exact form; it only becomes
  interesting when copies are perturbed and repaired — which is C2, not E.

## Open questions

1. **Product axioms.** Is S-3 the weakest defensible composition axiom, or must we also accept non-additive
   composition (interaction) without reintroducing a scalar weight?
2. **Asymptotic version.** Does the lemma persist for rate-based criteria on infinite families (entropy rate
   vs. generativity rate), or can a rate pair satisfy a total order in the limit? (conjectural; untested)
3. **Prioritizing without a scalar.** The viability filter needs no weights, but exploration may want
   priorities. Lexicographic ordering reintroduces a hard-coded scalar-like priority; is there a principled
   non-scalar refinement (e.g. a small certified predicate vector) or is refinement itself a scope error?
4. **C3 definition sharpness.** "New intervention-decodable classes" must be pinned to a horizon, an
   intervention alphabet, and the existing causal-state quotient; the boundary case where an intervention
   merely reveals a preexisting latent class (TW-0 + read access) needs an explicit rule.
5. **Repair cost (C2).** A world with a cheap universal "healer" gadget could hoard the repair credit; needs
   a cost model (agrees with lane on frames/wiring rather than being decided here).
6. **Frame coupling.** C6's representational invariance must *not* silently assume invariance under the
   moving-frame changes owned by the frame/wiring lane; the two invariances must be stated separately.
