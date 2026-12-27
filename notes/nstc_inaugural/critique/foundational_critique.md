# Adversarial foundational critique — The Necessary Spacetime of Computation

**Lane:** Foundational critique (inaugural cycle, Wave 1) · `notes/nstc_inaugural/critique/foundational_critique.md`
**Adversarial mandate:** hidden assumptions, dangerous overgeneralizations, silent geometry/clock/observer assumptions, trivialization-prone definitions, tensions among the program's own commitments, and falsifiable alternatives.

**Method and honesty statement.** Inspection-only audit. I read `NECESSARY_SPACETIME_PROGRAM.md`, `manuscript_necessary_spacetime.md` (currently a skeleton), and the inherited artifacts for Rounds 26–37 in depth: `manuscript_round26_round30_joint_cover.md`, `manuscript_round26_round31_refinement.md`, `manuscript_round26_round32_refinement.md`, the Round-33/34/35/36/37 nested manuscripts under `notes/round26_round32_*`, `notes/round26_round32_counterexample_errata.md`, `notes/round26_round32_next_objective.md`, `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `GOAL_SPEC.md`, key source files (`experiments/round26_round28/core.py`, `experiments/round26_round30/core.py`, `experiments/round26_round32/round33/round34/verifier.py`, `check_round26_round34.py`), the Round-37 claim ledger, and `sources/round26/round32/round33/round34/round35/round36/round37/source_validation.json`. I ran no verification suites, no `lake` builds, and no experiment code; every statement below about the corpus is from inspected text/code, and the two external prior-art checks (CSP consistency theory; automata parallel decomposition) were web searches whose identifiers are quoted in §6. I did **not** independently recompute digests, witness networks, or elimination traces.

---

## 0. Verdict in five sentences

1. The corpus's *process* discipline (exact certificates, independent verifiers, mutation testing, additive errata, preserved refutations) is genuinely strong and rare; nothing below accuses it of fabrication.
2. The three headline items the brief elevates — the Round-32 counterexample, the Round-34 "correlation-elimination memory premium", and the Round-37 "arbitrary-width consistency characterization" — all live in a single, extremely narrow universe class: **two point-like components, every action shared by both, environment-driven interleaving words, atomic simultaneous multi-participant firing at zero charged cost**; in this scope the model is a *synchronous* product with an external input sequence, so the program's clock-free/endogenous-time and no-simultaneity commitments are not exercised — indeed quietly contradicted — by its own flagship evidence.
3. The "memory premium" is a property of **one specification** (the certified R=7, A=7 counterexample spec), under **one particular** correlation-elimination definition (per-residual box fibers), measured in **one cost coordinate** (reachable local-state count); the only systematic family surveyed (Round-35's 150 specs) shows **no** spec-profile-level premium at all, and the round-level budget absence certificate is zero.
4. The Round-36/37 width hierarchy is structurally a rediscovery of classical bounded/k-consistency (Freuder 1978/1982; Dechter 1992) applied to a novel CSP encoding of reusable transition decisions, with a genuinely valuable Lean semantic bridge; its novelty ledger contains **zero external records** for the consistency-theory direction.
5. The most dangerous silent assumptions are not geometric but *chronometric and observational*: time is the index of an exogenous action word; each shared action is an instantaneous global synchronization; the observer is an omniscient, omnipotent experimenter who reads availability masks directly; and none of these coordination/observation resources is charged — in tension with the corpus's own Round-6 "free-clock subsidy" counterexample discipline and the brief's commitment to expose hidden coordination and initialization.

---

## 1. What the headline artifacts actually claim (scope anchors)

So that the critique cannot be dismissed as attacking a strawman, the precise inherited claims:

- **Round-32** (`manuscript_round26_round32_refinement.md` §1; `notes/round26_round32_counterexample_errata.md`): the k=2 "minimal-profile support factorization" necessity claim is **refuted** by a certified `k=2, R=7, A=7` all-shared spec (`experiments/round26_round32/counterexample.py`, certificate `experiments/round26_round32/data/counterexample_certificate.json`, `ok=true`): marginal minima `(3,3)` are jointly realizable while **all four** marginal-minimum option pairs fail all-pair guard correlation (`gc_pairs=0`, `joint=True`); at reachable local pair `(2,2)` the marginal support intersection is `{5,6}` while the conditioned residual is uniquely `6`. Lean: `CausalCounterexample.lean`, `complete_separation`. This is a real, certified, instructive discovery.
- **Round-34** (`notes/round26_round32_round33_round34_manuscript.md`): for that same certified spec, all 91 budget pairs `b1+b2≤14` are classified: unrestricted feasible iff `b1,b2≥3`; **lossless** (per-residual box fibers `E_q = A_q×B_q`) feasible iff `(b1≥6∧b2≥3)∨(b1≥3∧b2≥6)`; "correlation-elimination premium: peak `6−3=3` states; total `9−6=3` states." Cost table §3: unrestricted (3,3) = 6 states / 4 bits / 42 table entries / 84 table bits; lossless (6,3) = 9 / 5 / 63 / 168; `output/interface/internal/sync = 2/5/0/0` for all three profiles.
- **Round-35** (`notes/round26_round32_round33_round34_round35_manuscript.md`): benchmark of **150 canonical specs** obtained by reassigning the five defined successor entries of the single audited `R=3,A=3` regression (`3^5=243` raw → 150 retained), all actions shared `{0,1}`, profiles `n1,n2≤3`: 1182 distinct-support layouts; static pass 1182, refined pass 937, unrestricted 861, lossless 825; 36 layouts unrestricted-but-not-lossless; **`specs_no_lossless_at_profile = 0` at all nine profiles** and `static_without_lossless_at_any_permitted_profile = 0` — i.e., within this family there is *no spec-level, no profile-level, and no budget-level* lossless separation, only layout-level ones.
- **Round-36/37** (`notes/round26_round32_round33_round34_round35_round36_manuscript.md`, `..._round37_manuscript.md`, claims `R37AWK-01..08`): fixed-point elimination over partial assignments to reusable local-transition decisions at width `k`; Lean proves nesting (`accept_arbitrary_width_nesting`), full-width characterization (`accept_card_iff_exists_total_viable`, `full_width_accept_iff_exists_total_covering`) and the constructive bridge `total_viable_implies_genuine_lossless` / `full_width_accept_implies_genuine_lossless` ("no semantic-gap counterexample for this semantics"); the eight width-2 unrestricted-only survivors all have `|D|=14` and reject at width 4; survivor counts `937/835/833/833/825`; "least benchmark-sufficient width is 4."

The brief (`NECESSARY_SPACETIME_PROGRAM.md`, "Existing foundation") summarizes these as "the Round-32 counterexample to marginal support factorization, the Round-34 exact correlation-elimination memory premium, and the Round-37 arbitrary-width consistency characterization," and adds: "a two-component machine with three local states per component requires (6,3) or (3,6) lossless profiles under the specified marginal-reconstruction model. Investigate whether such phenomena reflect general principles."

---

## 2. Hidden assumptions inventory (with citations)

### H-A1 — Time is an exogenous action-word index, not an endogenous order

The availability semantics is interleaving semantics: behavior is quantified over **all finite action words** chosen by an external environment. `manuscript_round26_round30_joint_cover.md` §1: "Action `a` is globally enabled at `c` iff every participant has a local successor; firing updates participants and leaves nonparticipants unchanged; a disabled action is a global self-loop. There is no global clock, simultaneous global update, or free scheduler in the model." And §7 (Lean): "refinement commutation implies exact trace/mask availability **for every finite action word**."

The last clause of the quoted scope sentence is the problem: the model *does* contain a free scheduler — on the environment side. The environment chooses an arbitrary action (enabled or not; disabled attempts stutter, `mask a q = false ⇒ nxt a q = q`), the sequence of choices is totally ordered, and "time" in every experiment, witness, and reachability computation is exactly the index in that word (`experiments/round26_round30/core.py:384–390`, BFS over `word_for` along environment action choices). The residual `q`, both components, and the environment's choice all live on one global sequential timeline. The program's first two commitments ("There is no primitive global clock or independent time dimension"; "Time arises from causal relationships, local commitments…") are therefore *asserted but not exercised* by the flagship line: no causal-order-theoretic time is constructed; a classical word-index time is consumed. Contrast the genuinely endogenous family in the same corpus — the vendored Cadence recursion (`manuscript_necessary_organization_round25.md` §4: "Executed Cadence run traces refine to finite causal event structures with a local pass chain; no event record contains a clock/time field") — which the availability line does not use.

**Risk:** any "necessary spacetime" conclusion drawn from this line inherits a primitive global time order without declaring it — precisely the failure mode the brief's closing rule forbids ("all models must declare any synchronous/ticked/lattice/communication assumptions").

### H-A2 — Atomic instantaneous multi-participant firing (primitive synchronization)

When a shared action fires, **all participants update simultaneously** — this is a rendezvous synchronization primitive of the universe class, not a derived protocol. `experiments/round26_round30/core.py:384–390`:

```python
def step_global(q, st, a):
    if not RS.en(q, a): return q, st
    new = list(st)
    for i in RS.parts[a]:
        new[i] = trans[(i, st[i], a)]
    return RS.step[q][a], tuple(new)
```

Every enabled firing is an instantaneous, joint, barrier-synchronized update of *all participants and the abstract residual at once*. In the **all-shared two-component scope of Rounds 32–37** (`parts[a] = {0,1}` for every action — Round-35 §1, Round-37 §1), *every* event updates both components together: the model degenerates to a synchronous product of two registers driven by an external input. There is no asynchrony left at all; the only "distributed" content is the factorization of state information between the two registers. The regime where asynchrony is nontrivial — private or proper-subset actions — is exactly the regime excluded from scope, and it is exactly where the one general positive construction of the lossless theory is known to **fail** (Round-33 §4: the replicated lossless realization "fails for private/proper-subset-participant actions, recorded by a negative test").

The scope disclaimers compound the problem: `R37AWK-08` claims "no global clock/simultaneous update/free synchronization … introduced," and Round-35/36/37 §1 each assert "no global clock, simultaneous update or free synchronization is introduced." Read naturally, "no simultaneous update" is false in-scope (every firing is a simultaneous update of both components and the residual); read technically (no *tick* updating nonparticipants), it is true but misleading, because the primitive that remains — cost-free instantaneous global rendezvous on every event — is a far stronger physical resource than a clock tick.

**Risk:** the flagship line's headline numbers (premiums, widths, survivor counts) are all measured in a universe that grants every realization an unbounded, zero-price, instantaneous global synchronization channel on every step.

### H-A3 — Transition locality: no information flows at events

Each component's next state depends only on its own current state and the action: `trans[(i, st[i], a)]` (`experiments/round26_round30/core.py:388`); `local_trans(i,a,s)` reads only component `i`'s table (`experiments/round26_round28/core.py:62–64`). Components cannot learn each other's states when they interact — a deliberate minimalism (Arnold-style synchronized product *without* Zielonka's gossip functions), and it is what makes the support/fiber framework possible. But it means the universe class cannot represent the most basic physical interaction phenomenon (one region's state influencing another's transition at an event), and all "correlation" results are statements about *where information about the residual is stored*, never about *how information moves*. A theory of "necessary spacetime" whose flagship model forbids information exchange at events has silently assumed away communication — the very thing whose geometry the program wants to recover.

### H-A4 — Uncharged coordination and initialization

The Round-34 cost ledger hard-charges zero for coordination: `experiments/round26_round32/round33/round34/verifier.py:72` sets `'internal_channel_bits_per_step':0,'synchronization_clock_bits':0`, and the checker *enforces equality to zero* (`check_round26_round34.py:52`). Three uncharged shared-information resources follow:

1. **Global AND-enabledness.** `enabled(c,a)` is a conjunction over all participants (`experiments/round26_round28/core.py:65–70`) — a global evaluation computed by nobody, paid by nobody. Physically, deciding "all participants ready" is a consensus/rendezvous protocol; in the model it is a free oracle.
2. **Initialization agreement.** `Network.init()` returns the all-zero tuple (`experiments/round26_round28/core.py:61`), and the refinement requires `ρ(init) = q0` with initial supports containing the `q0`-closure — both components start in correlated agreement with the hidden residual without any initialization cost appearing in any published cost tuple.
3. **The rendezvous primitive itself** (H-A2).

This is in direct tension with the corpus's own earliest hard-won lesson. `COUNTEREXAMPLES.md` (Round-6, "Clock/free-clock boundaries"): "Any explicit clock port must charge phase labels/program; if uncharged, the free-clock subsidy reappears." The availability line reintroduces exactly this pattern one level up: an uncharged synchronization/coordination subsidy. The brief's commitment #4 ("Proposed physical realizations must account for actual resources; expose hidden coordination, scheduling, addressing, communication, initialization, and shared-information assumptions") is, for Rounds 26–37, unmet for items *coordination, communication, and initialization*.

### H-A5 — The observer is an omniscient, omnipotent experimenter, with a godlike enabledness oracle

The behavior-equivalence is: for **every** finite action word, the full availability-mask trace and per-component outputs must match the minimal residual quotient (`realizes_availability`, Round-30 §7). This observer (i) has unbounded adaptive control (chooses every next action arbitrarily), (ii) sees the outputs of *all* components, and (iii) **reads the availability mask directly**. Point (iii) is the sharpest: physically, an embedded observer discovers whether an action is enabled by attempting it and seeing whether the world changes — which cannot distinguish an enabled self-loop firing from a refusal; yet the semantics takes `mask_a(ρ(c))` as directly observable data. Any claim that these results characterize what an *embedded* observer could infer (brief, long-term question 6) is currently unsupported by the model, which assumes the strongest possible observer outside the universe. Partial-observation, finite-horizon, and single-component observers — the program's declared interest — are absent from the flagship line.

### H-A6 — Universe-class restrictions that are quietly strong

- Determinism and totality: specs are deterministic total transition systems with a stuttering convention; networks are deterministic. No nondeterministic, stochastic, or quantum universes are admissible, so "possible universes" claims are claims about a deterministic finite universe class only.
- Component outputs are **binary** (`obs : ι × R → Bool`, Round-30 §1) — real results are about 1-bit interfaces.
- Profiles count **reachable** states only; dead states excluded by convention (defensible, and the Round-28/Round-30 divergence is honestly analyzed in Round-31 Thm 5 — a strength).
- Distinct supports; exact supports; minimal residual quotient on the spec side — the spec-side observer-equivalence is *solved by fiat* (quotient taken before the question is asked), which pre-specifies the strongest behavioral equivalence and shrinks all realization classes accordingly.

### H-A7 — Benchmark narrowness

The 150-spec benchmark is not 150 independent structures: it is the single audited `R=3,A=3` regression with `q0`, masks `[7,1,4]`, outputs `[(0,0),(0,1),(1,0)]` and four disabled-stutter entries **held fixed**, and only the five defined successor entries reassigned (Round-35 §2). All 1182 layouts have profiles `n1,n2≤3`. The "least benchmark-sufficient width 4" (Round-37 §4) is a statistic of this one structural family — eight survivors, all with `|D|=14`, four size-2 and ten singleton domains (`N_D = 3^4·2^10 = 82944`). Nothing in the artifacts licenses reading "4" as a general constant of consistency depth, and the round's own caveats say so; the risk lives entirely in the program-level narrative that calls this "the Round-37 arbitrary-width consistency characterization."

---

## 3. Silent geometry/clock/observer assumptions — consolidated map

| Program commitment (`NECESSARY_SPACETIME_PROGRAM.md`) | Actual state in the Round 26–37 flagship line | Citation |
|---|---|---|
| No primitive global clock; no independent time dimension | Time = index of exogenous action word; global sequential order assumed | `manuscript_round26_round30_joint_cover.md` §1, §7; `core.py:384–390` |
| Time arises from causal relationships and local commitments | No causal-order time constructed; "endogenous local commitment/pass ordering" appears in Round-36/37 scope prose with **no executable counterpart** (grep of `round35/core.py` shows `pass` only as filter predicates; operational replay reuses the Round-30 environment-driven verifier) | Round-36/37 manuscripts §1; `round36/claims.tsv:9` |
| No background spatial lattice/metric/topology except in declared specializations | Honored *by vacuousness*: components are unlocated points; no topology, distance, or address exists to be recovered; geometry questions are unaskable in-scope | §1 model; Round-35 §1 |
| Expose hidden coordination, scheduling, communication, initialization, shared information | Global AND-enabledness, instantaneous rendezvous, and all-zero initial-state agreement are uncharged; channel/sync bits hardcoded 0 | `verifier.py:72`; `check_round26_round34.py:52`; `round26_round28/core.py` (`init`, `enabled`) |
| Distinguish observation from synchronization/actuation | Observer = scheduler = mask-oracle; actuation and observation are the same unseparated interface | Round-30 §1, §7 |
| Counterexamples are discoveries; treat refutations as assets | Strongly honored (Round-6 clock subsidy, Round-32 factorization refutation, cutoff retractions) — a genuine strength | `COUNTEREXAMPLES.md`; `notes/round26_round32_counterexample_errata.md` |
| Study which conclusions depend on which assumptions | Per-round inline scope caveats are excellent, but the **living assumption census stops at Round-23** (`ASSUMPTIONS.md:201`, last entry "Round-23 assumptions and scope (G26)"; zero mentions of Rounds 24–37) — the entire flagship line is absent from the corpus's own assumption ledger | `ASSUMPTIONS.md` |

**The deepest silent assumption** is a combination: the flagship universe class is *two synchronously-updating finite registers with a free global synchronization oracle, driven by an external input stream, observed by an omniscient experimenter*. Within that universe, the results are exact and verified. Every program-level sentence that describes them in the language of "spacetime", "causal organization", "memory of the universe", or "observers inferring their universe" is currently an unearned metaphor at one or more of these four points.

---

## 4. Dangerous overgeneralizations (O1–O8)

**O1 — From n=1 spec to a named program-level phenomenon.** The brief christens "the Round-34 exact correlation-elimination memory premium" a foundation item. The premium is established for exactly **one** specification (the R=7, A=7 counterexample spec). The only surveyed family (150 specs) has *zero* spec-profile-level and *zero* budget-level lossless separations (Round-35 §5: `specs_no_lossless_at_profile=0` at all nine profiles; `static_without_lossless_at_any_permitted_profile=0`). The correct current statement is: "one certified spec exhibits a state-count premium of 3 for a specific correlation-elimination property; in the one systematically enumerated family, no spec-level premium exists; frequency in general is unknown." The brief's question "Investigate whether such phenomena reflect general principles" is right; its naming of the premium as an existing foundation result pre-answers it.

**O2 — "Arbitrary-width consistency characterization" read as more than it is.** The general mathematical content of Round-37 is: (i) monotone nesting of acceptance in width (near-definitional for a downward-closed elimination fixed point); (ii) at full width `k=|D|`, acceptance ⟺ existence of a total viable allowed assignment ⟺ (constructively, in Lean) genuine lossless realizability. Full width is the *original exact decision problem* re-expressed as assignment-fixed-point search, with candidate count `N_D ≤ (1+d_max)^|D|` (82944 on the benchmark) — a characterization without any efficiency gain. The residual empirical content — "least benchmark-sufficient width is 4" — is a statistic of one 150-spec family, and the mechanism is transparent: width-4 rejection certificates are inclusion-minimal nonviable assignments of size ≤4 (Round-37 §3: "node count 9, max depth 4, 5 inclusion-minimal nonviable root causes"), i.e., the least sufficient width equals the benchmark's minimal-obstruction size — the classical consistency-depth phenomenon (§6, P1).

**O3 — Scope disclaimers that invert under natural reading.** "No simultaneous update … introduced" (R37AWK-08; Round-35/36/37 §1) in a scope where every action firing simultaneously updates both components and the residual (H-A2). If the disclaimer survives only by defining "simultaneous update" as "tick updating nonparticipants," the program must say so explicitly, because outside readers will parse it as "the model is asynchronous," which in the all-shared scope it cannot be.

**O4 — Terminology inflation: "correlation" and "memory".** "Correlation" here means a static non-product structure of a reachable-state relation (`box(E_q) ≠ E_q`); no probabilistic, causal, or information-theoretic content exists in the objects. "Memory" means reachable local-state count. The Round-33 next-objective note even titles the direction "Indispensable correlation and memory" (`notes/round26_round32_next_objective.md` §3). Readers will import intuitions from statistics and physics that the finite relational objects do not carry. Suggested fix: rename to "marginal reconstructibility gap" and "local-state count", or fix an operational scenario in which the terminology is earned (see E2/E6).

**O5 — Decorative endogenous-time prose.** "Endogenous local commitment/pass ordering" is asserted in Round-36/37 scope claims but corresponds to no construct in those lanes' code (H-A1, table §3). This is the exact "conclusion hidden in a hypothesis"-shaped failure the program's Lean discipline forbids, appearing at the prose level.

**O6 — Granularity slippage for the premium.** Round-34's premium is exact-profile- and state-count-relative. In bits it is +1 total (5 vs 4); in table entries +21 (63 vs 42); in table bits +84. Round-35 then shows the premium vanishes at every coarser granularity in the surveyed family. Any program-level citation should carry the granularity and metric, or it is not falsifiable.

**O7 — "Unbounded diagonal loss" is padding, not physics.** Round-33 §4's unbounded-loss family (m-state synchronous cycles, loss `m²−m`) uses **nonminimal** networks for a trivial constant spec with a known lossless `(1,1)` realization — the round says so, but the brief-level reader may take "unbounded loss for finite causal realizations" as a phenomenon about optimal systems. It is a statement that wasteful systems have wasteful marginals.

**O8 — Analogy laundering.** Round-33 §5 correctly labels the database/contextuality/tensor correspondences as structural analogies (Aho–Beeri–Ullman 1979; Fagin 1977; Abramsky–Brandenburger 2011, with "not an equivalence claim"). The risk is one level up: the program title converts a lossless-join/MVD statement into "necessary spacetime" vocabulary. Every future synthesis must re-derive, not inherit, the claim that these objects have any spacetime content at all.

---

## 5. Definitions likely to trivialize claims (D1–D6)

**D1 — Box-losslessness is a representation-repair, not (yet) a physical requirement.** The definition `E_q = A_q × B_q` per residual is introduced as the *repair* of the defect discovered in Round-32 (projection-then-intersection loses the conditioned relation). No observer, protocol, or physical scenario is fixed for which box-losslessness is the normative requirement; it is normative only relative to the very marginal-projection operation that was shown defective. Two trivialization consequences: (i) in the all-shared scope it is *always attainable* by diagonal replication at profile `(R,…,R)` (Round-33 Thm 4: every component mirrors the residual; fibers are diagonal singletons) — so the lossless-memory question is nontrivial only below `R` per component, and is answered by a universal trivial upper bound; (ii) it is known to *fail as a theory* exactly in the out-of-scope regime (private/proper-subset actions) where locality — the program's real target — lives. Until a canonical operational meaning is pinned (e.g., "two separated observers holding one component each must decide joint possibility without communication"), the "premium for eliminating correlation" is the price of a definitional choice, and rival choices give different prices (E2).

**D2 — Full-width "characterization" without algorithmic advance.** Width-`|D|` acceptance coincides with the exact criterion by construction of the over-approximation (all decisions fixed ⇒ over-approximation collapses to exact reachability). The characterization is therefore an equivalence between two exponential-time descriptions plus a *genuinely valuable* Lean constructive bridge (`total_viable_implies_genuine_lossless` constructs `g0,g1` and the fiber relation; `full_width_accept_implies_genuine_lossless` closes the semantic gap). The bridge is the round's real theorem; the "characterization" framing invites overestimation.

**D3 — Lean census: separate classical content from new content.** Of the 15 public theorems in `CausalArbitraryWidth.lean` (R37AWK-02), several formalize classical trivialities: `lossless_box_iff` is the join dependency `⋈[Q S_0 S_1]` (Aho–Beeri–Ullman 1979, acknowledged in Round-33 §5); `k2_box_iff_no_corner` is the elementary rectangle criterion; `accept_arbitrary_width_nesting` is monotonicity of a downward-closed pruning closure. The load-bearing new content is the concrete semantic bridge (D2) and the R32 separation chain in `CausalCounterexample.lean`. Program-level accounting should weight theorems by content, not count.

**D4 — Metric-relativity of the premium headline.** "3 states" (peak) is the chosen headline; the same object costs +1 bit, +21 entries, +84 table bits (Round-34 §3). Under a bits-per-component metric the lossless optimum (6,3) = (3,2) bits vs (2,2) bits. The premium's *existence* is metric-robust in this instance, but its *size* is not, and no theorem in the corpus compares premiums across metrics.

**D5 — "Least benchmark-sufficient width" is benchmark-indexed by construction.** The width hierarchy's rejection mechanism is the size of minimal nonviable partial assignments (the elimination tree's inclusion-minimal root causes, depth 4 on all eight survivors). Any future claim that "consistency depth k is necessary/sufficient for causal realizability" must be stated as: *relative to the distribution of minimal obstruction sizes in the spec family* — an explicitly statistical statement, currently measured on one family of 150 sibling specs (H-A7).

**D6 — Spec-side quotienting pre-solves the observation problem.** Taking the minimal residual quotient as "the behavior" bakes in the strongest behavioral equivalence (all words, full masks and outputs). Weaker, physically motivated equivalences (bounded probing, partial output observation, mask-blind observation) would merge residuals, enlarge realization classes, and change every number in the line — including possibly eliminating the premium (E6). The corpus's own early rounds (partial observation witnesses in `COUNTEREXAMPLES.md` Rounds 3–6) established exactly this class of effects for other models; the availability line never revisits it.

---

## 6. Prior-art boundaries and rediscovery risk (P1–P4)

The program's rule 7 demands prior-art verification with exact sources. Two directions central to Rounds 36–37 were not checked; both look like established theory applied to a new encoding.

**P1 — CSP consistency theory (Freuder; Dechter).** Round-36/37's fixed-point elimination over partial assignments of size ≤ k, with elimination by nonviability / eliminated-subassignment / no-extension, and acceptance iff the empty assignment survives, is a bounded-consistency (k-consistency-style) hierarchy over a CSP whose variables are decision keys `(i,s,a)` with domains `D(i,s,a)` and one reachability-coupled viability constraint. The classical anchors, verified by web search this session:

- Eugene C. Freuder, *Synthesizing constraint expressions*, CACM 21(11), 1978 — theory of consistency levels and an algorithm achieving any level of consistency; DOI `10.1145/359642.359654`.
- Eugene C. Freuder, *A sufficient condition for backtrack-free search*, JACM 29(1), 1982 — width/consistency-level interaction; DOI `10.1145/322290.322292`.
- Rina Dechter, *From local to global consistency*, Artificial Intelligence 55:87–107, 1992 — when bounded consistency guarantees global consistency; DOI `10.1016/0004-3702(92)90043-W`.

The inspected Round-37 novelty ledger (`sources/round26/round32/round33/round34/round35/round36/round37/source_validation.json`) contains **only the 11 records inherited from the Round-33 projection-loss line** (Aho–Beeri–Ullman 1979; Fagin 1977; Beeri–Fagin–Howard 1977; Rissanen 1977; Abramsky–Brandenburger 2011; Kolda–Bader 2009; Miettinen 2011; Metzler–Miettinen 2015; Pearl 2009; Amari–Nagaoka 2000; Pnueli–Rosner 1990) — zero CSP-consistency records, while the novelty matrix rows claim "own arbitrary-width fixed-point formulation." **Required action:** state and prove or refute the equivalence "Round-37 width-`k` acceptance = strong `k`-consistency on the decision CSP with reachability-coupled viability" (E8). Either outcome is publishable content; the current state is an unchecked rediscovery risk.

**P2 — Parallel decomposition of sequential machines (Hartmanis–Stearns; subdirect products).** Strip the veto (partial guards with AND-enabledness) from the availability model and what remains is the classical question: decompose a sequential machine's state into two synchronously-updated factors with output consistency — i.e., parallel decomposition via partition pairs / subdirect products. Verified anchors:

- Juris Hartmanis, *Symbolic analysis of a decomposition of information processing machines*, Information and Control 2(4), 1960; DOI `10.1016/s0019-9958(60)90744-0` ("replacing (decomposing) a complex finite state sequential machine by several simpler ones which operate in parallel").
- Hartmanis & Stearns, *Algebraic Structure Theory of Sequential Machines*, Prentice-Hall, 1966; and Hartmanis & Stearns, *Pair algebra and its application to automata theory*, Information and Control, 1964 (partition-pair theory).
- Demlová–Demel–Koubek, *On subdirectly irreducible automata*, ITA 15, 1981 — "An automaton is subdirectly irreducible iff it has no non-trivial parallel decomposition," with a polynomial decision procedure; DOI `10.1051/ita/1981150100231`.
- Masunaga–Noguchi–Oizumi, *A characterization of automata and a direct product decomposition*, JCSS 13(1):74–89, 1976.
- For the synchronized-product framework itself: Zielonka, *Notes on finite asynchronous automata*, ITA 21(2):99–115, 1987, DOI `10.1051/ita/1987210200991` — where shared-action firing moves all participants simultaneously, but Zielonka's processes may *learn* partners' states at events (gossip), which the corpus model forbids (H-A3).

Round-30/31 honestly cite Zielonka, Mazurkiewicz-trace literature, and Bruschi–Pighizzini–Sabadini for related-but-distinct facts; nothing cites the Hartmanis–Stearns/subdirect line for the decomposition-and-minimal-component-size question, which is the *same question shape* the Round-30/34 support-family framework answers. **The genuinely novel-looking element is the veto semantics** (partial local guards; readiness = support contains a mask-1 residual; global mask = AND of local readiness; refusal leaves everyone unchanged). The program should isolate the veto as the load-bearing novelty and test whether it changes the classical decomposition boundaries (E8b), rather than implicitly presenting the whole framework as new.

**P3 — Acknowledged-but-elevable analogies.** Round-33 §5's correspondences (join dependencies; contextuality; tensor factorization) are labeled structural analogies with citations — good practice. The elevation risk is the program brief's (§"Existing foundation") and the manuscript title's. Nothing in Rounds 32–37 proves a theorem about spacetime, contextuality, or tensors; the correspondences are dictionaries.

**P4 — What I assess as genuinely new and defensible** (so the critique is calibrated): (i) the certified GC-necessity separation (R32) — marginal-minimum all-pair GC is sufficient but not necessary for k=2 joint realizability, with a Lean-checked witness and exact option enumeration; (ii) the *exact-profile* lossless-memory classification for the R=7 spec with verified witnesses and exclusion certificates (R34); (iii) the transition-aware necessary filter and its certified separation ladder (R35); (iv) the Lean constructive bridge from full-width consistency to genuine lossless realizability (R37 `total_viable_implies_genuine_lossless` / `full_width_accept_implies_genuine_lossless`) — a real semantic-gap-closing theorem; (v) the verification infrastructure pattern (independent verifiers that reconstruct from raw inputs, 15–37 mutation tests, blinded filtering isolation). These survive the critique *within their scopes*.

---

## 7. Tensions among the program's own foundational commitments (T1–T8)

**T1 — Endogenous-time commitment vs. exogenous-word semantics.** Commitment bullets 1–2 of the brief vs. H-A1/H-A2. The flagship line consumes a global sequential time (action word index) and a global synchronization primitive, then declares itself clock-free. The Cadence line (Rounds 24–25) in the same corpus *does* build endogenous event orders — the two semantics families are never reconciled, and the brief cites only the philosophy, not the mechanism, for the new program.

**T2 — "No spatial assumptions" honored by vacuousness vs. "geometry from computation" as the ambition.** The flagship line has no spatial structure *at all* (no topology, no distance, no addressing) — so nothing in it can be a nontrivial "emergent geometry" result. The corpus's genuine spatial content lives in the CA line (Rounds 9–18: dependency cones, boundary transducers, communication volume `Omega`, causal streaming memory `q_min`, layout-minimized radii — see `manuscript_cellular_spacetime.md`). The two lines use *incommensurable cost ontologies* (local-state counts and table bits vs. radius/depth/volume/streaming-memory states); no translation exists. The brief's foundation list merges them under a spacetime title without flagging that its three headline items answer organization questions in a spatially vacuous model, while its geometric results (e.g., Rule-150 matched-spectrum cost separations) are never mentioned. A synthesis that does not first reconcile these ontologies will produce category errors.

**T3 — "Expose hidden coordination/communication/initialization" vs. zero-charged rendezvous, zero-charged AND-enabledness, zero-charged initialization.** See H-A4, and the corpus's own Round-6 counterexample ledger. This is the clearest internal-consistency violation: the program's discipline was *proven necessary* by its own Round-6 witness, and the flagship line silently exempts itself from it.

**T4 — "Distinguish observation … from synchronization" vs. observer = scheduler = mask-oracle.** H-A5. For a program whose long-term question 6 is observer inference, the flagship observer is maximally unphysical: outside the universe, unlimited actuation, direct mask readout.

**T5 — Additive history vs. first-principles rewriting.** The living manuscript is an empty skeleton ("Inaugural cycle not yet populated"), which is correct practice; but it means the *narrative* content of the program currently lives only in the brief — the document most exposed to O1–O8. The first synthesis pass should include a semantics census of inherited headline results (which time, which observer, which cost charges each consumes) before any theorem is elevated.

**T6 — "Independently audit inherited results" vs. governance decay.** The living assumption census `ASSUMPTIONS.md` stops at Round-23 (`ASSUMPTIONS.md:201`); Rounds 24–37 — including everything the brief names as foundation — have zero entries, despite the file's own ledger discipline ("Any theorem/claim must name the assumptions it consumes"). The per-round manuscripts carry inline caveats, but the corpus-level instrument for assumption tracking was abandoned mid-corpus.

**T7 — Lean-bridge directionality.** The R37 Lean file models the *filter semantics* and its concrete viability, and the auditors verified nonvacuity; but the Python operational semantics (Round-30 network verifier, the reference for "genuine lossless") is not itself formalized. "No semantic-gap counterexample for this semantics" (R37AWK-02) means: for the Lean file's semantics. A two-way conformance fuzz (E7) is still open, and the audit trail itself contains a residual P2 (dead verification branch, `verifier.py:358–359`, per `notes/round26_round32_round33_round34_round35_round36_round37_adversarial_worker_final3.md`) and pending post-audit finalization (manifest doc hashes, `stage-5.md` placeholder) recorded by the lane's own final adversarial report.

**T8 — Model-concentration in adversarial auditing.** The independent adversarial audits persisted for Rounds 35, 36 and 37 each explicitly name `lunaroute/deepseek-4.1-flash:max` as the auditing model (Round-35 §7, Round-36 §6, Round-37 final3 report) — the same model family as the default executor; the Round-34 persisted audit reports do not state their auditing model (`notes/round26_round32_round33_round34_adversarial_worker_final2.md`). The new roster mixes models across *research* lanes; the flagship's *audits* were not demonstrably cross-model. The brief's "alternate models when checking claims" is satisfied for process but weakly satisfied for the specific headline items this critique targets.

---

## 8. Concrete falsifiable hypotheses and experiments (E1–E8)

Each is executable with existing infrastructure, states its prediction, and would — in the stated direction — refute or force revision of an inherited interpretation. All are exact-arithmetic compatible.

**E1 — Premium-frequency census (the basic missing statistic).**
*Hypothesis:* spec-profile-level lossless premiums are not rare (or: are rare) among generic two-component all-shared specs.
*Design:* enumerate or uniformly sample two-component all-shared deterministic specs over `R∈{3,4}`, `A∈{2,3}`, all mask/output patterns (quotient-deduplicated as in Round-30's 6,012-spec universe); for each spec, compute minimal unrestricted profile and minimal lossless profile (Round-30 solver + Round-34 lossless DFS) within a declared cutoff.
*Predictions to test:* frequency of `min_lossless > min_unrestricted` at spec-profile granularity; distribution of the gap. *Status of prior evidence:* two data points — one spec with gap 3 (Round-32/34 spec), one 150-spec family with gap 0 (Round-35). Any result above ~0% falsifies "the benchmark family is representative"; ~0% falsifies the general-principle reading of the brief.
*Cost:* bounded by the existing `2^R` cutoff machinery; reuse `experiments/round26_round30/` and Round-34 lanes additively.

**E2 — Definition-sensitivity of the premium.**
*Hypothesis:* "the correlation-elimination memory premium" is a function of the chosen correlation-freeness definition, not a single robust quantity.
*Design:* on the same spec set as E1, compute minimal profiles under rival definitions: (a) current per-residual box `E_q = A_q×B_q`; (b) global box of the unindexed relation `E`; (c) one-component determinacy (each component's local state determines the residual class — supports refine to a partition); (d) GC-only (Round-31 all-pair guard correlation, no box condition). 
*Predictions:* for the R=7 spec, (c) should force the replicated (7,7)-scale optimum vs the (6,3) box optimum — if the premium ranking across (a)–(d) is not stable on a random family, the premium is definition-relative and must be reported as such (O4/D1). If all four definitions give the same profile frontiers on ≥95% of specs, my critique's D1 is weakened and the definition is defensibly canonical.

**E3 — Communication-for-memory frontier (test the zero-channel convention).**
*Hypothesis:* the premium is partly an artifact of the universe forbidding charged communication (`internal_channel_bits_per_step` fixed to 0 by construction, `verifier.py:72`).
*Design:* extend the Round-34 model with an explicit per-step k-bit message exchanged between components (charged in the cost tuple), i.e., a third primitive alongside veto and memory; search the joint frontier `(n0+n1, k)` for the R=7 spec and the E1 family.
*Predictions:* if a lossless-equivalent realization exists at profile (3,3) with 1 bit/step, the "3-state premium" is really a memory-vs-communication tradeoff point, and the zero-channel convention materially shaped the headline. If no k<⌈log R⌉ bit channel dissolves the premium, the premium is robust within this semantics family. Either result is a new theorem-shaped finding and directly serves the Round-33 next-objective §3 ("distinguish state-count, bit, table and interface costs") — which no executed round has yet done for communication.

**E4 — Endogenous-time re-derivation (Cadence semantics).**
*Hypothesis:* the Round-34 premium is an artifact of the interleaving/rendezvous universe and does not survive a message-passing time ontology.
*Design:* restate the R=7 spec realization problem in the vendored Cadence two-node semantics (`manuscript_necessary_organization_round25.md` §4; `Cadence.Network.TwoNode`, send-before-receive, charged messages, no environment word), where "shared action firing" must be *implemented* by message exchange; ask whether minimal lossless profiles change, and whether the veto-AND semantics is even realizable there at bounded cost.
*Predictions:* if the premium persists with the same value, it is semantics-robust across the corpus's two time ontologies (strong evidence for T1 being harmless); if it changes or dissolves, the headline is universe-relative and the endogenous-time commitment contradicts the program's own foundation. This is the single highest-priority experiment for program coherence.

**E5 — Private-action / partial-participation extension (exit the degenerate scope).**
*Hypothesis:* the lossless-memory theory (box fibers, replication upper bound, width filters) does not extend coherently to private/proper-subset actions — the regime where locality and asynchrony are real and where replication already fails (Round-33 §4 negative test).
*Design:* define candidate box analogues for fibers restricted to participant sets; test each for: necessity for lossless realizations (R35-style filter necessity), trivial attainability (R33-Thm-4-style replication), and premium existence (E1-style census) on small private-action spec families (Round-28's `seed8`-class universes exist already).
*Predictions:* a coherent extension with preserved theorems would defeat my O3/H-A2 scope objection for the *next* round; failure to find any nontrivial definition would confirm that the current lossless theory is an artifact of the all-shared degenerate scope.

**E6 — Observer-relativization of realizability.**
*Hypothesis:* the premium (and parts of the realization theory) depend on the omniscient mask-and-output observer (H-A5, D6).
*Design:* recompute minimal lossless profiles for the R=7 spec and the E1 family under (i) mask-only observation, (ii) single-component output observation, (iii) finite-horizon-T behavioral equivalence (merge residuals accordingly).
*Predictions:* if the (6,3) premium vanishes under (i) or (ii), "correlation elimination" is observer-relative and the embedded-observer narrative must be rebuilt bottom-up; if it is invariant across all four observation models, the premium gains genuine content and my H-A5 objection loses force.

**E7 — Lean↔Python conformance fuzzing (semantic-gap stress test).**
*Hypothesis:* corner-case specs separate the Round-37 Lean semantics from the Python operational replay despite the "no semantic-gap counterexample" claim (T7).
*Design:* auto-generate degenerate specs — `R=1`; `A∈{0,1}`; constant masks; unreachable residuals; all-decision-unused layouts; singleton-domain decision spaces; `q0`-only reachability — run each through full-width `width_filter.py` acceptance, the Round-30 operational verifier, and a hand-translation into the Lean `ConcreteViableFull` hypotheses; compare verdicts exactly.
*Predictions:* any divergence is a genuine semantic-gap discovery (the exact asset class this program values); full agreement across ≥10^4 corner specs upgrades the R37 bridge claim from "no counterexample found in-scope" to "stress-tested conformance."

**E8 — Prior-art equivalence translations as mathematical experiments.**
*E8a:* Prove or refute: "Round-37 width-k acceptance equals strong k-consistency (Freuder 1978) on the decision CSP whose constraint is reachability-coupled viability." A proof demotes the R36/37 framework to a rediscovery *plus* the Lean bridge; a refutation isolates exactly which ingredient (the closure/over-approximation coupling) is new. Either way the novelty ledger must be rewritten with the CSP anchors of §6-P1.
*E8b:* Prove or refute: "availability realization at profile (n0,n1) with the veto removed coincides with subdirect/parallel decomposition (Hartmanis–Stearns partition pairs) of the minimal DFA with output-consistency constraints." Then isolate the veto as the delta and characterize whether collective refusal *creates* decomposability that classical theory forbids (the Round-30 chain family — one component counting L states vetoes for all — is the natural first test case).

---

## 9. Steelman — what is solid and what would change my mind

**Solid, keep:** the R32 separation and its additive errata chain; the R34 exact-budget classification with witnesses *and* exclusion certificates; the R35 separation ladder (static → refined → operational → lossless) with minimality under a declared ordering; the R37 Lean constructive bridge; the verification-infrastructure pattern (independent reconstruction from raw inputs, mutation rejection, blinded filter isolation); the preservation of refutations (cutoff retractions, Round-33 errata). The per-round scope honesty is unusually high; most of my findings target the *gap between the brief's framing and the artifacts' scopes*, plus a handful of genuinely silent assumptions (H-A2, H-A4, H-A5) and an unchecked rediscovery direction (P1).

**What would defeat the critique:** (i) E4 positive — the premium re-derived in Cadence message-passing time with the same value; (ii) E2 negative — rival correlation-freeness definitions agree on frontiers; (iii) E1 positive — premiums common at spec-profile granularity in random families; (iv) E3 negative — no bounded communication dissolves the premium; (v) a theorem that the rendezvous/AND primitives are themselves implementable from cheaper, charged primitives at bounded overhead (which would convert H-A2/H-A4 from hidden subsidies to derived, priced resources). Conversely, E1≈0, E2 divergence, E3 positive, or E4 negative each independently force a rewrite of the brief's "Existing foundation" paragraph.

---

## 10. Findings / Surprises / Open questions

### Findings
1. The flagship line's universe class (two components, all-shared actions, environment words, atomic simultaneous firing, free AND-enabledness, all-zero init, omniscient mask-reading observer) is incompatible at four points with the program's own clock-free/endogenous-time and expose-hidden-coordination commitments (§2 H-A1/A2/A4/A5, §3, §7 T1/T3/T4).
2. The "memory premium" has n=1 spec-level instance; the one surveyed family shows zero spec-profile-level premium; frequency in general is unmeasured (§4 O1, E1).
3. Round-36/37's width hierarchy is a bounded-consistency rediscovery risk with zero external novelty records for the consistency direction; the veto semantics, not the consistency machinery, is the likely genuine novelty (§6 P1/P2, E8).
4. Box-losslessness is a representation-repair without a fixed operational meaning; trivially attainable by replication in-scope, and its theory is known to fail exactly where locality begins (private actions) (§5 D1, E5).
5. Governance decay: the living assumption census stops at Round-23; the last fourteen rounds — all named as foundation — have no census entries; flagship audits were single-model-family (§7 T6/T8).

### Surprises
1. `manuscript_round26_round30_joint_cover.md` §1 contains, in one paragraph, both the free-scheduler denial and the semantics that presupposes one — the strongest internal contradiction I found (§3, H-A1).
2. The corpus proved the uncharged-clock-subsidy lesson in Round 6 and then built its flagship line on an uncharged rendezvous and uncharged initialization (§2 H-A4).
3. "Endogenous local commitment/pass ordering" appears as load-bearing scope prose in Round-36/37 with no executable counterpart in those lanes (§3, O5).
4. The 150-spec benchmark is one regression's successor-table orbit — 1182 layouts that are, structurally, a single family (§2 H-A7).

### Open questions (ranked)
1. Does any spacetime-necessary claim survive translation into a model with a nontrivial observer, a priced rendezvous, and endogenous time (E3/E4/E6)?
2. What is the true frequency and the definitional robustness of the lossless premium (E1/E2)?
3. Is the veto-AND availability semantics the corpus's genuine novelty delta over classical parallel decomposition, and what does it change (E8b)?
4. Can the Round-36/37 consistency results be stated as theorems *about minimal obstruction size distributions* rather than benchmark statistics (O2/D5)?
5. What is the reconciliation of the two cost ontologies (states/bits of the organization line vs. radius/volume/streaming-memory of the CA line) required before any unified "spacetime" synthesis (T2)?

---

## Appendix — primary artifact index

| Artifact | Path |
|---|---|
| Program brief | `NECESSARY_SPACETIME_PROGRAM.md` ("Existing foundation"; commitments; "No hidden geometry or clocks") |
| Living manuscript (skeleton) | `manuscript_necessary_spacetime.md` |
| Availability model + scope sentence | `manuscript_round26_round30_joint_cover.md` §1, §7 |
| Environment-driven global step (code) | `experiments/round26_round30/core.py:384–390` |
| AND-enabledness / all-zero init (code) | `experiments/round26_round28/core.py` (`enabled`, `init`) |
| Zero-charged sync/channel (code) | `experiments/round26_round32/round33/round34/verifier.py:72`; `check_round26_round34.py:52` |
| Round-32 counterexample + errata | `experiments/round26_round32/counterexample.py`; `experiments/round26_round32/data/counterexample_certificate.json`; `notes/round26_round32_counterexample_errata.md` |
| Round-32 corrected manuscript | `manuscript_round26_round32_refinement.md` |
| Round-33 projection loss / replication | `notes/round26_round32_round33_manuscript.md` §1–§5 |
| Round-34 premium + budget classification | `notes/round26_round32_round33_round34_manuscript.md` §1–§5 |
| Round-35 benchmark + absence certificate | `notes/round26_round32_round33_round34_round35_manuscript.md` §1–§7 |
| Round-36 width-1/2 consistency | `notes/round26_round32_round33_round34_round35_round36_manuscript.md` |
| Round-37 arbitrary-width | `notes/round26_round32_round33_round34_round35_round36_round37_manuscript.md`; claims `experiments/.../round37/claims.tsv` (R37AWK-01..08) |
| Round-37 final adversarial audit (residual P2s, pending finalization) | `notes/round26_round32_round33_round34_round35_round36_round37_adversarial_worker_final3.md` |
| Round-37 novelty ledger (11 inherited records, no CSP entries) | `sources/round26/round32/round33/round34/round35/round36/round37/source_validation.json` |
| Assumption census (ends at Round-23) | `ASSUMPTIONS.md:201` |
| Free-clock-subsidy counterexample discipline | `COUNTEREXAMPLES.md` (Round-6) |
| Cadence endogenous-time line | `manuscript_necessary_organization_round25.md` §4 |
| CA spatial-cost line (incommensurable ontology) | `manuscript_cellular_spacetime.md` |
| Motivating next-objective ("indispensable correlation and memory") | `notes/round26_round32_next_objective.md` |
| External prior-art anchors (verified this session) | Freuder 1978 DOI `10.1145/359642.359654`; Freuder 1982 DOI `10.1145/322290.322292`; Dechter 1992 DOI `10.1016/0004-3702(92)90043-W`; Hartmanis 1960 DOI `10.1016/s0019-9958(60)90744-0`; Hartmanis–Stearns 1966; Demlová–Demel–Koubek 1981 DOI `10.1051/ita/1981150100231`; Masunaga et al. 1976 JCSS 13(1); Zielonka 1987 DOI `10.1051/ita/1987210200991` |
