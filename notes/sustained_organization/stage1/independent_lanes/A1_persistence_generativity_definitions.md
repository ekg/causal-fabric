# A1 — Persistence and generativity: finite operational definitions

*Independent lane A1, Stage 1 (sustained causal organization). Scope: operational finite definitions only; no priority claims. Tool constraint note: no web search was available in this lane, so all external literature references are flagged as verification debt (§7).*

## 1. Finite experimental frame

**Def 1.1 (Finite intervention world).** W = (X, I, δ, o, Y):
- finite state set X, finite intervention alphabet I containing no-op ⊥;
- δ: X × I → X, deterministic (nondeterministic control: δ(x,i) ⊆ X nonempty; all definitions below extend with sets replacing states);
- readout o: X → Y into finite Y.

A word w = i_1⋯i_t has length t; δ_w is its composition; the trace is τ_w(x) = (o(x), o(δ_{i_1}x), …, o(δ_w x)) ∈ Y^{t+1}. Interventions are do-actions, not conditional observations; no probability is assumed unless declared.

**Def 1.2 (Residual behavior and finite quotient).** For x, x′ ∈ X, write x ≡ x′ iff τ_w(x) = τ_w(x′) for every word w. Then Q = X/≡ is the minimal Moore machine of W. For finite W, ≡ is computed by partition refinement, and agreement on all words of length ≤ |X|−1 suffices (standard expressive-completeness bound, checkable by induction on refinement depth). Certificate: the list of Q-blocks plus, for each pair of distinct blocks, one distinguishing word of length ≤ |X|−1.

**Def 1.3 (Bounded experiment set).** E ⊆ I^{≤T} finite; x ≡_E x′ iff τ_e(x) = τ_e(x′) for all e ∈ E. Warning (§5): ≡_E at bounded T is in general **not** a congruence for δ, so persistence claims must be stated on X or on full ≡, never on the depth-T quotient Q_E.

## 2. Distinctions, roles, liveness

**Def 2.1 (Distinction; live).** A distinction is a predicate b: Q → {0,1}. It is live if both classes are nonempty. A role is a live distinction (so role sides are unions of Q-blocks and observable without hidden state). The constant distinction is excluded as a role; it would "persist" vacuously.
Liveness certificate: two reachable states x_0, x_1 and a word w with b([x_0]) ≠ b([x_1]), exhibited by τ_w.

**Def 2.2 (Realized distinctions).** For a support set S ⊆ X (possible states under a declared schedule), support(S) ⊆ Q is the set of blocks meeting S and D(S) = {b live on Q : b is non-constant on support(S)}.

## 3. Persistence through interventions, damage, repair, re-encoding

**Def 3.1 (Damage class).** A damage model is a finite family D of maps (or nondeterministic maps) d: X → X or X → nonempty P(X), declared with number of events k and damage type (intervention words, local overwrite/erasure, carrier excision as nondeterministic map). D may be adversarial.

**Def 3.2 (Repairer and its information).** A repairer is a policy that after a damage event may apply at most m interventions and read at most the outcome of declared checkpoint experiments e ∈ E_read. Its access A = (m, E_read) is part of the definition. An omniscient repairer that reads x directly must be declared and costed separately, because it changes verdicts (§5, §7).

**Def 3.3 (Passive persistence).** Role b persists passively through D iff for every d ∈ D and every x, b([d(x)]) = b([x]); i.e. each d maps each role side into itself on Q. Certificate: check b∘d = b on one representative per Q-block, all d ∈ D.

**Def 3.4 (Functional persistence with repair and re-encoding).** Role b persists functionally with (D, A) iff for every d ∈ D, every role class c ∈ {0,1}, and every pre-damage x with b([x]) = c, there is a repair policy p using only A (so depending only on the checkpoint readout, not on x) with a word of length ≤ m such that after repair b = c. The microstate need not be restored, only the role class.
Certificate: finite table (d, c, readout outcome) ↦ repair word, plus simulation over the table's preimages; the repairer's limited access is declared.
**Re-encoding:** a role may migrate from W to W′ when there is a relation R ⊆ Q × Q′ that is total and surjective on the relevant supports, preserves transitions and outputs (full bisimulation checked by partition refinement), and carries b to b′. Certificate: the finite relation R with checked clauses. Pre- and post-repair carriers may be disjoint; no state overlap is required.

**Def 3.5 (Exact periodic persistence).** x is exactly periodic under word w, |w| = p ≥ 1, iff δ_w(x) = x. Certificate: (x, w) with the finite trajectory. A fixed point is p = 1 (stasis).

## 4. Three verdicts and finite controls

- **EP (exact periodic):** ∃ x, w with δ_w(x) = x.
- **FP (functional):** ∃ live role b and declared (D, A) such that b persists passively or functionally (possibly with re-encoding).
- **CG (continued generativity):** there is a finite witness chain of strict refinement growth: supports S_0, S_1, …, S_L with D(S_0) ⊊ D(S_{t_1}) ⊊ … , each strict step certified by an explicit new distinction b* realized later but not earlier, and each new distinction retained (persists under the declared D, A) for the remainder of the window. Fixed-frame saturation: support(S) ⊆ Q, so refinement chains in one fixed world have at most |Q|−1 strict steps and at most ⌊log_2 |Q|⌋ jointly separable bits. Hence "continued" is necessarily a declared growing frame/vocabulary or an asymptotic family.

**Definitional consequence.** With retention included, CG ⇒ FP (each retained generated distinction is a persisting role). "Raw novelty" without retention is a separate diagnostic G_novelty and is maximized by noise; it is not generativity.

Four finite controls (hand-checkable):
1. **Stasis.** X = {0,1}, all i act as identity, o = 0. EP yes (p=1); no live role, so FP no; CG no.
2. **Clock.** X = Z_3, i increments, o = x mod 3. EP yes (p=3); FP yes passively against any bijective-word damage class; CG no (D(S) stops growing after one step).
3. **Noise.** X = {0,1}, δ(x,i) = {0,1} for all x,i, o = x. EP no; FP no for any live role (every d collapses both supports onto {0,1}; the pre-damage role value is not retained); G_novelty nominal high; CG no (no persistent new distinction).
4. **Redundant register.** X = {0,1}^3 with bits (a,b,c), o = identity, all experiments make all 8 states distinguishable (Q = X). Intervention gen nondeterministically sets (b,c) ∈ {(0,0),(1,1)}; D overwrites b := 0; repairer observes (b,c) (E_read) and spends m = 1 to set b := c. Role "a" (bit1) persists passively through D; generated distinction "g = (b = c = 1)" is realized after gen, survives D plus repair, and jointly with a gives 4 separable classes over support {000,100,011,111} (strict refinement, +1 bit). EP not needed for this example.

**Strictness.** EP does not imply FP (stasis); FP does not imply CG (clock); register gives FP and CG together; noise gives none. Together the controls establish that the three verdicts are distinct, that FP/CG are not certified by duration (stasis, clock) or by output variety (noise), and that EP says nothing about liveness or generativity.

## 5. Failure modes

1. **Constant-role triviality.** Constant predicates persist under everything; require the liveness witness in every persistence claim.
2. **E too weak / coarse quotient.** Small E makes ≡_E coarse, so distinct microstates merge and damage looks harmless. Report E or use full ≡.
3. **Bounded-T misquotient.** "Persistence on Q_E" can be ill-defined since δ may split Q_E-blocks. Use full residual equivalence or state-set assertions.
4. **Free omniscient repair.** An x-reading controller restores any surviving class; the verdict changes without the world changing. Declare and cost A.
5. **Canonical reset confused with retention.** A state-only repairer cannot recover a class value lost when d merges the role supports (d(S_1) ∩ d(S_0) ≠ ∅ for all states reachable under the same policy). Escape requires redundancy elsewhere in W (shared organization) or extra controller access (elementary; see Def 3.4 and control 4, where storage in c permits repair of b).
6. **Noise rewarding.** Scores monotone in output variety/entropy are maximized by noise, which retains no distinction.
7. **Clock rewarding.** Scores monotone in duration or period are maximized by passive clocks (arbitrary p via a lookup state).
8. **Stasis rewarding.** Scores monotone in "role alive forever" are maximized by frozen fixed points with no liveness or generativity.
9. **Carrier identity fallacy.** Requiring overlapping pre/post carriers rejects legitimate re-encoded FP; requiring disjointness rejects ordinary passive persistence.
10. **Vocabulary leakage.** Calling a distinction "new" after enlarging E reports observer change, not world generativity. Fix E within a witness; declare expansions.

## 6. Profile instead of scalar

By the controls, no scalar monotone in duration alone separates clock from register; none monotone in variety alone separates noise from register; and a scalar high on both is fooled by a clock with noisy output. Operationalize a **profile** (a vector/poset, not a number):

Π(W) = (LiveRoles, PersistenceTable, GenerationChain)

- LiveRoles: finite set of live distinctions with witnesses.
- PersistenceTable: for declared (D, A), the roles persisting passively/functionally with repair witnesses.
- GenerationChain: the finite refinement chain with new-distinction witnesses and rank increments.

Compare component-wise (inclusion/refinement partial order or Pareto family) and report the profile; any scalar summary must be task-defined and come with the underlying witnesses.

## 7. Prior art (verification debt; no priority claims)

web_search was unavailable in this lane; the following are *candidate* standard lineages only, with citations, exact terminology, and any novelty claim left as verification debt for a source lane:
- Moore-machine behavioral equivalence, partition refinement, distinguishing words (standard automata).
- Bisimulation and behavioral relations (Park, Milner).
- Causal states / ε-machines and coherent-structure discovery (Crutchfield; Rupe & Crutchfield, cited in DIRECTION).
- Viability kernels and controlled invariance (Aubin; viability in games).
- Organizational closure / autopoiesis (Maturana, Varela); informational individuality (Krakauer et al., cited in DIRECTION).
- Resilience and repair in distributed systems / fault-tolerant automata.
No priority claim is made; duplicates and alternative names are unverified.

## Findings

- **F1.** Persistence is not a property of a world or a state but of a triple (role, damage model, repairer access); changing D or A changes the verdict without changing W.
- **F2.** Every component has a finite certificate: exact period (state + word), liveness (two states + separating word), role well-definedness (partition refinement with distinguishing words ≤ |X|−1), persistence (finite damage × role-class repair table), re-encoding (finite bisimulation relation), generativity (refinement chain with witness pairs). All are exhaustively checkable on finite W.
- **F3.** Collapse necessity: if a damage map merges the role supports, a readout-limited repairer cannot restore the distinction from the post-damage state alone; retention needs redundancy elsewhere, extra access, or a restricted D.
- **F4.** Fixed-frame saturation: CG is bounded by |Q|−1 refinement steps and ⌊log_2 |Q|⌋ jointly separable bits; continued generativity needs a growing frame/vocabulary or an asymptotic family, which must not be conflated.
- **F5.** With retention included CG ⇒ FP; the four controls show strictness and show EP independent of liveness and generativity.

## Surprises

- **S1.** Each naive definition has a degenerate maximizer (constants for "survives interventions", noise for "novelty", frozen points for "durable role"); the multi-component profile is forced by these corners.
- **S2.** Re-encoding decouples role persistence from carrier overlap: pre- and post-repair carriers can be disjoint, while a canonicalizing repair may destroy all micro-history yet restore the role class.
- **S3.** Repairer access silently changes robustness verdicts: the same world passes an omniscient-repairer test for any damage that keeps one state per class.
- **S4.** Bounded-T observational quotients are not congruences, so "persistence on the observed quotient" can fail to be well-defined even in finite worlds.

## Open questions

- **O1.** Quantitative stability frontier: trade off damage strength (overwrite fraction / collapse size), repair budget m, readout access |E_read|, and redundancy required to keep a role distinguishable; finite Pareto per world, then parametric families for A2 lower bounds.
- **O2.** Multi-role composability: when do N roles persist and remain jointly separable? The rank bound suggests a lattice/matroid structure for jointly realizable distinctions; check whether its rank is the natural resource.
- **O3.** Asymptotic generativity: can a uniformly described family {W_n}, |W_n| = n, carry a witness chain of length ω(1) with fixed E? Yes would separate organization from state count; no would be a finite obstruction to indefinite generativity.
- **O4.** Gap between exact and functional persistence in families: examples where every exact periodic orbit is shattered by admissible damage yet a functional role persists (or vice versa); currently only finite controls.
- **O5.** Is Q from Def 1.2 the causal-state quotient of the observability lane? If so, quantify persistence there and count transition storage and runtime separately (context baseline rule). Unverified here.
- **O6.** Closed world vs open world: whether damage is a do-intervention or an exogenous stochastic perturbation, and how the definitions change when the environment is folded into X.
