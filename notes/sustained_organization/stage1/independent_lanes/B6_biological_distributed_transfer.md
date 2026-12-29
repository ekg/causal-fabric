# B6 — Transfer to biological cells/ecosystems and engineered distributed systems

Lane: B6 (independent lane, Stage 1). Task: evaluate what from this programme transfers to (1) biological
cells and ecosystems and (2) engineered distributed systems; separate general mathematical claims from
domain-specific ones; catalogue analogy failure modes; propose concrete operational tests for self-repair,
regulation, and distributed reliability; avoid agency/biology overclaims.

Evidence level: **no code, no shell, no numerics in this lane** (STRICT write-one-file guard). Every
transfer claim is labelled **proved** (a finite statement about the finite models of `context.md`),
**conjectural** (a proposed correspondence needing domain data), or **refused** (a claim this lane
declines to import). Conventions are reused verbatim from `context.md`: Boolean dynamics on a ring of
`N = 3t` cells, `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`, parties `(x_i, y_i)`, and the allowed-operation
separation of static tensor conversion, nearest-neighbour causal realization, and observer access.

Cross-lane dependency: the finite definitions of `B1_repair_selfmaintenance_models.md` (Def 2.1
self-maintaining set, Def 2.2 repair reachability `x ⇒_ℐ W`, Def 2.3 strong restoration, Def 2.5
autocatalysis, Def 2.6 closure, NC1–NC5) and the coordinates of `D2_noise_static_generativity_controls.md`
(C1 retention, C2 repair, C3 generativity, C5/C6 audits, no total preorder) are the carrier of anything
claimed here. This lane imports; it does not redefine.

## 1. What transfers: general mathematical claims (domain-free)

These are proved about declared finite structures and mention no cell, organism, or network. Transfer is
not analogy; it is instantiation, valid exactly when a system can be exhibited with the named components.

- **G1 (repair needs a declared intervention class; proved).** `B1` Def 2.2: repairability of `x ∈ D` is
  a property of the triple `(F, ℐ, V)`, never of `F` alone. "This system repairs itself" is
  underdetermined until `ℐ` is named. Falsifiable in the domain: two systems with identical dynamics and
  different declared `ℐ` get opposite verdicts.
- **G2 (repair distance is not damage size; proved).** `B1` §7: repair cost is not monotone in Hamming
  weight, and a maximal-weight state (`111` under rule 90) can be a kernel state repaired in one flip.
  Transfer: lesion size, node count lost, or "percent damaged" are not proxies for repair cost.
- **G3 (retention is injectivity on finite deterministic worlds; proved).** `D2` W3': a finite
  deterministic system cannot be a noise world; genuine stochasticity must be a channel. A
  deterministic "noisy-looking" rule is instead a nilpotent-forgetting control (`D2` TW-2/TW-2b, rules
  90/102 on `N = 2^k`), which is a different failure mechanism.
- **G4 (no-free-scalar lemma; proved).** `D2` §3: no scalar satisfying additivity, retention
  monotonicity, activity monotonicity, and shelf invariance exists. Domain indices (entropy-type
  measures, "complexity", health scores, SLO-style robustness numbers) cannot be total orders; a partial
  order plus Boolean audits is admissible, a scalar is not. This is the most transferable negative result.
- **G5 (algebraic dependence on a baseline; proved where the identity holds).** `context.md` stopping
  rule: a metric algebraically fixed by an exact baseline (flattening rank, causal-state quotient
  `ceil(log2(max class count))`, distinct message rows) is not an independent predictor, in any domain.
- **G6 (shelf invariance as an adequacy condition; proved).** `D2` W6: appending an uncoupled component
  must not raise an organization criterion. "We added monitoring redundancy and the score went up" is
  exactly the noise shelf; the audit is portable.

Summary: G1–G6 constrain what a domain measurement can mean, and their content is conditional — they
never describe what a biological or engineered system actually is.

## 2. What does not transfer: domain-specific claims (refused or conditional)

- **D1 (thermodynamic/energetic readings; refused).** A price inequality obstructs conversions; it is
  not a protocol and not physical energy (`context.md`). Mapping a rank price to ATP cost, copy number,
  or wall-clock latency is a separate, unproved physical model owned by the domain.
- **D2 (fitness, selection, function; refused).** `V ⊆ X` is a declared subset, not reproductive
  success, and `ℐ` is not a mutation rate or selection pressure. No result here says whether a system
  *should* be viable; "this models evolution" is refused.
- **D3 (agency, goals, decisions; refused).** `B1` Def 2.3's repair map `ρ` is a partial function, not
  an agent: no scheduler, no preference, no outcome evaluation appears. "The cell decides", "the network
  heals itself", "the ecosystem optimises" are overclaims.
- **D4 (reproduction, metabolism; out of scope).** `D2` W4: one-step replication `(a,b) -> (a,a)` is
  idempotent and carries no generativity. Nothing here models growth, metabolism, or heredity;
  "autocatalytic" (`B1` Def 2.5) is a Boolean support-closure property, not a chemical cycle.
- **D5 (scaling/exponent claims; conjectural).** Ring-atlas results at `N = 3t`, `t = 2^k` are exact
  for those `N` only; extrapolation to genome-scale cells or 10^5-node datacentres needs domain data,
  and `context.md` forbids an exponent from a small fit.
- **D6 (frame and wiring cost; conditional).** A statement computed under free local invertible maps
  says nothing about nearest-neighbour causal cost in a membrane or a lab network. Any "the organism
  pays X" claim requires an explicit physical/wiring model.
- **D7 (biological identity of components; refused).** Whether components are cells, parties
  `(x_i, y_i)`, or modules changes `ℐ` (`ℐ_flip` vs `ℐ_reset` vs module swap) and therefore every repair
  number (`B1` Open question 4). That is a domain modelling decision, not a transferable theorem.

## 3. Analogy failure modes (each with a witness)

- **AFM-1 scale conflation.** Cost-1 repair on the 3-cell ring (`B1` E2) read as "repair is cheap in
  cells". Witness forbidding the inference: `B1` T5 and the open question on growth with `N`.
- **AFM-2 alphabet smuggling.** A rich domain `ℐ` (stress response, pod reboot, channel gating) is
  called self-repair while the verdict was computed under `ℐ_flip`. Witness: `B1` NC4 — `ℐ_free` makes
  repair vacuous. Rule: publish `ℐ`, per-operation cost, and who supplies the scheduler.
- **AFM-3 viability smuggling.** `V` observed from data (surviving clones, live nodes) presented as the
  model's viability region while `F` was fit separately. Witness: `B1` NC2/NC3 — degenerate `V` makes
  restoration vacuous. Rule: specify `(F, ℐ, V)` jointly and pass the vacuity controls.
- **AFM-4 noise-shelf inflation.** Inert additions (dormant spores, unused replicas, idle monitors)
  raise a persistence number without changing decodable structure. Witness: `D2` W5/W6, S-3.
- **AFM-5 deterministic-noise confusion.** A deterministic network that looks messy is treated as
  suffering random failure. Witness: `D2` W3' and TW-2/TW-2b — the activity is a nilpotent transient.
- **AFM-6 static-or-cycle reward.** Periodic maintenance (circadian, liveness probe, seasonal
  succession) scored as high organization. Witness: `D2` W1/W1k — orbit length `2^k`, retention maximal,
  generativity 0, `C_mu = k`.
- **AFM-7 retention reported as reliability.** Injective copy of state called "reliable", conflating C1
  with C2. Witness: TA-2/TA-3 below; the coordinates must be reported separately.
- **AFM-8 thermodynamic relabeling.** A static rank price presented as Joules, ATP, or latency.
  Witness: `context.md` allowed-operation separation (§2 D1).
- **AFM-9 borrowed purpose vocabulary.** "Self-maintaining" read as homeostasis, "autocatalytic" as
  metabolism. Witness: `B1` E3 (support-closed swap map, no production) and E4 (shift rule). Rule: write
  "`F`-invariant set inside `V`" and "support-closed" in domain-facing text.
- **AFM-10 one-domain success generalized across domains.** Engineering has designer-supplied `ℐ` and
  `V`; an ecosystem has neither, and the observer is inside the boundary. Witness: `context.md` 3
  (separate past/future access) — the failure is undeclared scope, not a false equation.

## 4. Concrete operational tests (exact, finite; baseline and null result named)

**TA-1 self-repair (after `B1` Def 2.2/2.3).** (1) Fix finite `X`, update `F`, viability `V`, and an
explicit list `ℐ` with per-operation cost. (2) Build the graph on `X` with `F`-edges free and `ℐ`-edges
costed; compute `d(x) = min{cost : x ⇒_ℐ W}` over self-maintaining `W ⊆ V` for each `x ∈ D`.
(3) Report the distribution of `d`, the collapse set (`d = ∞`), the minimal repair alphabet, and as a
separate Boolean whether a scheduler outside `ℐ` is required. (4) Baselines: `ℐ_flip` alone, and grouped
interventions charged once (`context.md` grouped-trace baseline); a function of these is not
independent. (5) Degenerate passes that invalidate the test: `ℐ = ℐ_free` (NC4), repair landing only in
transients (NC2), a unique global attractor inside `V` (NC5). (6) Licenses only: "self-repairing under
`ℐ` at worst-case cost `k`" — nothing about adaptiveness or physical cost.

**TA-2 regulation (after `context.md` causal quotient).** (1) Fix a finite system with an intervention
alphabet and separate past/future access. (2) Compute the causal-state quotient class count and
persistent bit cost `ceil(log2(max class count))` for a fixed clock/layer model — the exact baseline,
unbeatable for the same task. (3) Report it against retaining all `w` bits, linear observability rank,
ordinary time-cut rank, and query caching, with transition storage and runtime counted separately.
(4) Operationalize "can this system regulate?": for each quotient class, does an admissible intervention
change the future class? Publish the per-class table, not a rate. (5) Degenerate passes: full access to
past and future both (`context.md` 3), or a bit cost equal to the baseline integer exactly (stopping
rule). (6) Licenses only a storage price for a declared transition model — not control authority, not
information the cell "uses", not bandwidth.

**TA-3 distributed reliability (after `D2` §5).** (1) Represent the system as `M = (X, T, A)` with
failure modelled as stochastic channels (`D2` W3'), not deterministic noise rules. (2) Score each
replication/repair design on the fixed vector: C1 retention at a stated horizon; C2 minimal repair
alphabet and worst-case cost; C3 count of new intervention-decodable classes; C5 hoarding audit; C6
invariance under re-coordination and re-indexing. No weights; incomparable designs stay incomparable.
(3) Mandatory audits: shelf test (adding `k` idle replicas or an uncoupled monitor must raise no
coordinate, `D2` W6); nilpotency control (a deterministic failure model must be checked for nilpotency,
not called noisy); stasis control (the no-failure all-identical design must score C3 = 0). (4) Baseline
for any proposed reliability index: exact message/quorum count for the stated task (distinct truth-table
rows, `context.md` baseline 3); if the index is a function of it, stop reporting it. (5) Degenerate
passes: replica counting (`D2` W4), reachable-state counting, periodic liveness cycles (W1k).
(6) Licenses a partial-order comparison — never an availability percentage or a robustness tier.

**TA-4 analog transfer protocol (cells/ecosystems; the only admissible shape).** Do not transfer a
metric. Transfer the checklist: name `F`, `X`, `V`, `ℐ`; label evidence (proved / numerically supported
/ conjectural); run NC1–NC5; declare observer access; state whether wiring/realization is charged. If a
domain quantity cannot be written as `(F, ℐ, V)` or `(X, T, A)`, the transfer fails there and must be
reported as a failure.

## 5. Imported overclaim guards (for domain-facing prose)

No intentional verbs: repair is reachability, regulation is class separability under interventions,
reliability is a coordinate vector, self-maintenance is `F(W) ⊆ W` inside `V`. No evolutionary verbs: no
reproduction, selection, adaptation, or fitness enters any theorem here (`D2` W4 is why replication
counts carry no generativity). No energetic verbs: no price is a physical cost until a physical model is
supplied. No universality from small `N`: every number is exact at its stated `(N, t, rule)`. No agency:
where an observer appears, its access is part of the specification. Negative results are preserved:
`B1` E3/E4 and `D2` W1/W2/W4/W5/W6 are counterexamples, and dropping them drops the result.

## Findings

1. **Transfer is of constraints, not descriptions.** The portable content is G1–G6: definitions and
   negative results that constrain what a domain measurement can mean. Each becomes a conditional
   statement only once the domain supplies `(F, ℐ, V)` or `(X, T, A)`.
2. **The two domains transfer asymmetrically.** Engineered systems have designer-supplied `ℐ` and `V`,
   so G1/G6 and TA-1/TA-3 apply nearly verbatim; cells and ecosystems have neither and the observer sits
   inside the boundary (AFM-10), leaving only the checklist TA-4 plus an explicit declaration gap.
3. **The most transferable single result is negative** (G4): it survives both crossings unchanged and
   needs no domain modelling to state.
4. **Every test has a cheap degenerate pass** — `ℐ_free`, full past+future access, replica counting,
   the shelf test — all exact, finite, and checkable before any domain data is collected.
5. **Cost splits in every domain.** Intervention count (TA-1) and transition storage/runtime (TA-2/TA-3)
   are separate coordinates; averaging them into one number is G4 again.

## Surprises

1. **The strongest anti-analogy witness is a 3-cell ring.** `B1` E2/E4 already refute "viability implies
   production" and "rule-90 behaviour is generic" at `N = 3`; no domain counterexample is needed to
   block the naive transfers.
2. **A finite deterministic system cannot be noisy** (G3), so encoding "random failure" as a CA-like
   rule silently produces nilpotent forgetting — the noise-shelf and nilpotency controls must be
   distinguished before any domain comparison.
3. **Damage-size orderings are invalid** (G2), and the maximal-weight kernel state `111 -> 000` under
   rule 90 is repaired in one flip.
4. **Ecological scope makes the observer an intervention.** Sampling disturbs the ring, so TA-2's
   separated past/future access is the binding constraint, not the dynamics.
5. **Retention and generativity separate even in engineering**: a maximally retaining replica set (W1,
   W4) can be zero-generative, so retention-keyed indices call it organized while nothing new is made.

## Open questions

1. **Who may declare `ℐ` and `V` in a cell or ecosystem?** TA-4 requires the domain to declare them;
   whether a principled, non-arbitrary procedure exists, or the declaration is unavoidably
   observer-relative, is unresolved (conjectural; also a scope question for the coordinator).
2. **Grouped vs single-site interventions in biology.** A stress response is naturally grouped and
   charged once; TA-1 item 4 delegates the comparison to the linear-sensor baseline. Whether repair cost
   is invariant under grouping is open.
3. **Does repair cost grow with `N`?** `B1` T4/T5; nothing here settles scaling, and `context.md`
   forbids exponent claims from small rings. This is the main quantitative gap blocking realistic
   biological or datacentre instantiation.
4. **Charging wiring/realization.** TA-3 assumes a transition model; the frame/wiring lane owns frame
   pricing (`context.md` first open target), so TA-3 must state its frame and compare fixed/best/worst.
5. **Is a partial order usable for engineering decisions?** `D2` Open question 3; practice wants a
   total order and the programme refuses one. No evidence here decides whether that refusal is a
   robustness feature or an adoption obstacle.
6. **Physical energy model.** Whether a resource model consistent with the allowed-operation separation
   can exist (ATP, copy number; power, bandwidth) is entirely open (§2 D1).

## Cross-lane seams and explicit non-claims

Seams: `B1` owns the repair/vacuity definitions used by TA-1; `D2` owns the coordinates used by
TA-2/TA-3; the frame/wiring lane owns frame pricing (TA-3.4); the causal-quotient lane owns the exact
class-count computation (TA-2); the observability lane owns grouped-vs-single interventions (TA-1.4).

Non-claims: nothing here asserts a fact about any actual cell, ecosystem, organism, network, or service;
nothing asserts self-repair, homeostasis, adaptation, agency, evolution, or energy consumption by any
physical system; no domain number is produced and no analogy is offered as evidence. Every
domain-facing sentence is a condition to be checked, not a result.
