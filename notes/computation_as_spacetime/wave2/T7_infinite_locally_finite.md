# T7 — Infinite and locally finite causal fabrics: compactness, gluing, cofinal limits, and global-section obstructions

*Wave-2 Theory angle T7. 1 January 2027.*

## 0. Orientation record (per AGENTS.md, citing `DIRECTION.md`)

**Conceptual question.** `DIRECTION.md` asks what organization a world must possess for sustained, generative computation, and warns against installing time, geometry, or a single ontology into the answer. T7 asks the order-theoretic part of that question at the infinite boundary: which global fabrics can exist as coherent (possibly open-ended) causal histories built from locally finite constraints, and where do compactness, gluing, and cofinal-limit arguments succeed or fail?

**Alternatives and assumptions.** The report deliberately restricts to the **classical actual-history specialization**: a single strict partial order `(E, ≺)` of event occurrences. Conflict, disjunctive causation, possibility fabrics, indefinite causal order, and obstruction-first presheaves are outside this angle; Section 7 states what changes. No global time, coordinates, spatial lattice, or primitive state slice is assumed. A countable event set is treated as a *derived* property of finite rule systems from finite data, not as an axiom.

**What counts as progress / boundary / failure.** Progress: sharp theorems separating local finiteness, finite causal pasts, bounded cover degree, bounded comparability degree, and finite branching; compactness and gluing theorems with explicit hypotheses; constructions of infinite histories with no terminal limit event. Boundary: counterexamples where local conditions do not glue, where compactness fails, and where an "infinite obstruction" reduces to a finite or non-compact witness. Failure: treating a cover graph (syntactic locality) as effective causal dependence, or claiming infinite geometry necessity without a cost model.

**Against proxy progress.** The value of these results is in exact hypotheses and separating witnesses, not in theorem count. Several results are elementary consequences of standard order theory, König's lemma, and the constraint compactness theorem; no literature novelty is claimed for those, only their placement and sharp boundaries in the fabric program.

---

## 1. Definitions

Throughout, `(E, ≺)` is a strict partial order. Write `x ≼ y` for `x = y` or `x ≺ y`. For `x ≼ y`, the closed interval is `[x,y] = {z : x ≼ z ≼ y}`. `P^-(x) = {z : z ≺ x}`. `x` is covered by `y`, written `x ≺_c y`, iff `[x,y] = {x,y}`; call `x ≺_c y` a **link**. The **cover valency** of `e` is the number of links incident to `e`. The **comparability degree** of `e` is `|{z : z comparable with e}|`.

- **(LF) Locally finite:** every `[x,y]` is finite. This is the causal-set axiom ([Surya 2019], §3, Definition, item 3: `|I[x,y]| < ∞`, exclusive interval).
- **(PF) Past-finite:** every `P^-(x)` is finite. This is Winskel's "principle of finite causes" in prime event structures ([W1 A1 §2.1], citing van Glabbeek–Plotkin 2009 §4.5–4.6) and the sample-space condition `Ω_g` of classical sequential growth ([Surya 2019], §6.1–6.2).
- **(FF) Future-finite:** every `P^+(x)` is finite.
- **(UFB / LFB)** Finite upper/lower branching: every event has finitely many upper/lower links. **Bounded cover valency** is a uniform bound on both.
- **Directed:** any two events have a common upper bound. A **cofinal chain** is a chain `C` such that every event is below some element of `C`. A **terminal event** is a maximal event. A **limit event from below** is an event `e` with `P^-(e) ≠ ∅` and no maximal element in `P^-(e)` (no lower link). A **terminal limit event** is both maximal and a limit from below.

LF, PF, FF, and the degree conditions are independent in the ways recorded below; this is the main source of sloppy claims about "locally finite fabrics."

---

## 2. Local structure and the absence of limit events

### Proposition 1 (closed intervals under LF)

Let `(E,≺)` be LF.

1. **Links exist.** Every non-minimal event has a lower link; every non-maximal event has an upper link.
2. **Cover generation.** `≺` is the transitive closure of `≺_c`: for all `x ≺ y` there is a finite saturated chain `x = x_0 ≺_c x_1 ≺_c ... ≺_c x_n = y`.
3. **Shape below an event.** For every `e`, every nonempty chain subset of `P^-(e)` has a greatest element. Every maximal chain in `P^-(e)` is either finite or has order type `ω*` (the order type of the non-positive integers). In particular no event lies above an infinite strictly increasing sequence `x_0 ≺ x_1 ≺ ...`.
4. Consequently there is **no terminal limit event** in an LF fabric; more strongly, if `P^-(e)` is nonempty then `e` has at least one immediate predecessor. `N ∪ {∞}` with `n ≺ ∞` is therefore not LF (its interval `[0,∞]` is infinite), and no LF fabric can be obtained by adjoining a top event above an infinite strictly increasing chain.

*Proof.* (1) Fix `x ≺ e`; `[x,e]` is finite, so choose a maximal `y ∈ [x,e] \ {e}`. Any `z` with `y ≺ z ≺ e` would lie in `[x,e]`, contradiction; hence `y ≺_c e`. The upper-link case is dual. (2) Take a chain in the finite interval `[x,y]` of maximal cardinality; consecutive elements have nothing between them, so are links. (3) Let `S ⊆ P^-(e)` be a nonempty chain and pick `c ∈ S`. The set `S ∩ [c,e]` is finite and contains every element of `S` above `c`; it has a greatest element `g`, which is the greatest element of `S` since any `s ∈ S` below `c` is below `g`. For a maximal chain, the same argument shows that above any element of the chain there are only finitely many chain elements, giving a successive-predecessor descent from the maximum of order type at most `ω*`. An infinite strictly increasing sequence below `e` would lie in a finite interval `[x_0,e]`. (4) Immediate from (1) and (3). ∎

*Relationship to prior work.* (2) is standard for interval-finite posets; the lecture notes of Jipsen (2018, slide 9) pose the equivalence "interval-finite iff the cover relation is the smallest binary relation whose transitive closure is `≤`" as an exercise. I give the one-direction proof needed here; the converse fails, as Proposition 2 shows. Surya's LF condition is explicitly interval cardinality, not past-finiteness ([Surya 2019], §3; contrast the explicitly past-finite dynamical sample space in §6.1–6.2).

### Proposition 2 (LF is stronger than cover generation and than "no limit links")

1. **Cover generation does not imply LF.** Let `E = {x,y} ∪ {z_n : n ∈ N}`, with `x ≺ z_n ≺ y` and the `z_n` pairwise incomparable. Then `x ≺_c z_n` and `z_n ≺_c y`, so every comparable pair has a finite saturated chain, every maximal chain has length two, yet `[x,y]` is infinite and `P^-(y)` is infinite. This is an **infinite parallel fan**: unbounded alternative histories merged at a single event.
2. **Bounded cover valency plus link existence does not imply LF.** Take `x`, `y`, an infinite rooted binary tree `T` of finite binary strings above `x`, and `b`, with: `x` below every node of `T`; nodes of `T` ordered by ancestry; `x ≺_c b ≺_c y`; every node of `T` below `y`; and `b` incomparable with every node of `T` outside `x`. Every non-minimal event has a lower link, every non-maximal event has an upper link, and cover valency is at most 3 (`b` has valency 2, `y` has unique lower link `b`), yet `[x,y]` contains all of `T` and is infinite. Here `y` is a maximal event with a lower link but infinite past; non-LF is caused by an infinite antichain of parallel pathways, not by a missing link or an infinite fan-in at `y`.
3. Neither example can be an actual history generated from finitely many initial events with finite fan-in (Proposition 5); they are possibility-fabric gluings.

### Proposition 3 (separating PF, LF, and the degree conditions)

Let `|L(e)|` be cover valency and `deg_c(e)` comparability degree.

1. **PF ⇒ LF.** `[x,y] ⊆ P^-(y)` (for `x ≺ y`); finite past implies finite interval. Converse fails: `(Z,<)` is LF with every interval finite, bounded cover valency 2, but no event is past-finite (and no event is future-finite).
2. **Bounded comparability degree ⇒ LF**, because if `[x,y]` is infinite then `y` is comparable with infinitely many elements. The converse fails: `(Z,<)` is LF but every element has infinite comparability degree.
3. **Bounded cover valency ⇏ LF** (`N ∪ {∞}`; and Proposition 2(2) even with links everywhere). **LF ⇏ bounded cover valency**: the star `{r} ∪ {a_n}`, `r ≺ a_n`, is LF and past-finite, with `r` of infinite cover valency.
4. **LF + PF ⇏ uniformly bounded past.** In `N × N` with the product order, `[0,(i,j)]` is finite, `P^-((i,j))` is finite of size `(i+1)(j+1) − 1`, has antichain width `min(i,j)+1`, and cover valency 4. Thus finite causal pasts can have unbounded cardinality and unbounded width across the fabric.
5. **LF + PF + bounded cover valency ⇏ infinite history.** An infinite antichain has cover valency 0; the infinite height-2 fence (`a_n ≺ b_n ≻ a_{n+1}`, no other comparisons) has cover valency 2, and even bounded comparability degree 2, is infinite, LF and PF, with no infinite chain. The antichain has no causal influence at all; the fence is connected with height 2. Unbounded height or directedness must be added (Section 3).
6. **A past-finite poset can have a top only if it is finite** (`E = P^-(T) ∪ {T}`), and an infinite directed PF poset has no maximal event.

The table summarizes the principal witnesses.

| witness | LF | PF | FF | cover val. bdd | comp. deg. bdd | shape |
|---|---:|---:|---:|---:|---:|---|
| finite diamond | yes | yes | yes | yes | yes | finite fork–join |
| `(N,<)` | yes | yes | no | yes | no | sequential ray, no terminal |
| `(Z,<)` | yes | no | no | yes | no | bi-infinite chain |
| `N ∪ {∞}` | **no** | no (∞) | no | yes (2) | no | terminal limit event |
| star `r ≺ a_n` | yes | yes | no | no | no | infinite past-finite fan-out |
| infinite antichain | yes | yes | yes | yes (0) | yes (0) | no influence |
| infinite fence | yes | yes | yes | yes (2) | yes (2) | infinite, height 2; no infinite chain |
| binary tree (ancestry) | yes | yes | no | yes (3) | no | branching, no merging |
| `N × N` product | yes | yes | no | yes (4) | no | finite pasts, unbounded width |
| `P_fin(S)`, `S` countable | yes | yes | no | no | no | directed, cofinal chain |
| `P_fin(S)`, `S` uncountable | yes | yes | no | no | no | directed, no cofinal chain |
| `T` with merged top (Prop. 2(2)) | **no** | no | yes | yes (3) | no | infinite parallel fan |

---

## 3. Compactness, cofinal limits, and finite-stage gluing

### Theorem 4 (König compactness for infinite causal histories)

Let `(E,≺)` be a poset and `x ∈ E`. Suppose every event has finitely many upper links (locally finite future branching). If there are chains of arbitrarily large finite cardinality above `x`, then there exists an infinite strictly increasing sequence `x = x_0 ≺_c x_1 ≺_c ...` (a cofinal-in-height infinite history). Consequently, if `P` is additionally LF, that sequence has no upper bound in `P` and therefore no terminal limit event.

*Proof.* Form the rooted tree `T` whose nodes are finite saturated chains starting at `x`, with children obtained by appending one upper link. Each node has finitely many children; unbounded height means `T` has nodes at every finite level. König's lemma (every infinite finitely branching rooted tree has an infinite branch) gives the sequence. LF forbids an upper bound `z` by Proposition 1(3). ∎

**Sharpness.** Finite branching is essential. Let `E = {r} ∪ {a_n : n ∈ N} ∪ {c_{n,k} : 1 ≤ k ≤ n}` with `r ≺_c a_n` and `a_n ≺_c c_{n,1} ≺_c ... ≺_c c_{n,n}`. This is LF and PF, has chains of length `n+2` above `r` for every `n`, yet has no infinite chain (any chain lies in one finite branch). The root `r` has infinitely many upper links. The example is countable, past-finite, and cannot be generated by a finite bounded-fan-out rule from a finite initial state if the fan-out is bounded (Proposition 5).

*Literature.* The tree argument is König's lemma; a standard statement is [Penn notes, Theorem 3.13] (search lead; the proof above is self-contained and does not depend on a page-specific formulation). It is the order-theoretic compactness statement behind "arbitrarily long finite histories force an infinite history" — with the finite-branching hypothesis made explicit.

### Theorem 5 (cofinal ω-chain for countable directed fabrics)

Every countable upward-directed poset has a cofinal chain `p_0 ≼ p_1 ≼ ...`. If the poset is infinite and has no maximal element, the chain can be chosen strictly increasing and no event bounds it. If the poset is infinite and past-finite, it has no maximal element (Proposition 3(6)), so it has no terminal event.

*Proof.* Enumerate `E = {a_0,a_1,...}`. Set `p_0 = a_0`; given `p_n`, choose `p_{n+1}` above both `p_n` and `a_{n+1}` (directedness). Cofinality is immediate from `a_n ≼ p_n`. If `E` has no maximal element, then for each `p_n` there is a common upper bound `u` of `p_n` and `a_{n+1}`, and since `p_n` is not maximal we may choose `p_{n+1} > p_n` above `u` as well; the sequence is strictly increasing and cofinal. If some event `z` bounded the whole chain, every event would be below some `p_n ≼ z`, so `z` would be a top and hence maximal; hence no bound exists when there is no maximal element. Finally, if `E` is infinite and PF, directedness forces any maximal event to be a top (given `m` maximal and `q` arbitrary, a common upper bound of `m,q` must equal `m`), and a PF poset with a top is finite by Proposition 3(6); hence no maximal event exists. ∎

*Clarification.* LF alone does **not** exclude maximal events with infinite past: an infinite star-fan with top, `E = {T} ∪ {a_{n,k} : 1 ≤ k ≤ n}` where each `a_{n,1} ≺ ... ≺ a_{n,n} ≺ T` and the `n` chains are pairwise incomparable, is LF, past-infinite at `T`, directed, and has a top with infinitely many lower links. What LF excludes is a terminal *limit* event above an infinite increasing chain (Proposition 1(3)). Infinite PF fabrics cannot have such a top, and infinite open histories such as `(N,<)`, `N×N`, `P_fin(N)`, and the binary tree have no terminal event.

### Theorem 6 (countability cannot be dropped: directed PF fabric without cofinal chain)

Let `S` be an uncountable set and `P_fin(S)` the poset of finite subsets of `S` ordered by inclusion. Then:

1. `P_fin(S)` is LF and PF: for finite `A ⊆ B`, `[A,B] ⊆ P(B)` is finite; `P^-(A) ⊆ P(A)` is finite.
2. It is upward-directed with least element `∅` and has no terminal event.
3. It has **no cofinal chain**: every chain of finite sets is at most countable (two distinct sets of the same cardinality are incomparable), so its union is countable, whereas cofinality would require every singleton `{s}` to lie in the union.
4. Every principal past is finite, yet the pasts are unbounded in cardinality (`|P(A)| = 2^{|A|}`).

Thus countability (or a chain condition/cofinality hypothesis) in Theorem 5 is essential. `P_fin(N)` satisfies the same local properties but is countable and directed, so it *does* have a cofinal chain `∅ ⊂ {0} ⊂ {0,1} ⊂ ...`.

### Theorem 7 (finite-stage gluing characterization of PF and cofinal presentations)

1. **General.** A poset is past-finite iff every event lies in a finite order ideal; equivalently, `P` is the directed union of its finite order ideals.
2. **Countable.** Every countable past-finite poset `P` is the union of an increasing ω-chain of finite order ideals `I_0 ⊆ I_1 ⊆ ...`; consequently every interval of `P` lies in some finite stage and `P` is LF. Conversely, any union of an increasing ω-chain of finite order ideals is PF and LF.
3. **Countable directed cofinal form.** Every countable, upward-directed, past-finite poset `P` admits a cofinal sequence `p_0 ≼ p_1 ≼ ...` with `P = ∪_n ↓p_n` and each `↓p_n` finite. If `P` is infinite it can be chosen strictly increasing; it has no terminal event and is a colimit of the finite fabrics `↓p_n`.
4. **Non-PF obstruction.** `(Z,<)` has no nonempty finite order ideal, so it is not a union of finite ideals, although it is LF. Thus "locally finite" is not the right hypothesis for finite-stage gluing; past-finiteness is.

*Proof.* (1) If `P` is past-finite, `↓e` is a finite ideal containing `e`; finite unions of finite ideals are finite ideals, and these are directed under inclusion. Conversely if every `e` lies in a finite ideal `I`, then `P^-(e) ⊆ I` is finite. (2) Enumerate `E = {e_0,e_1,...}` and put `I_n = ↓{e_0,...,e_n} = ∪_{i≤n} ↓e_i`; finite by PF, an ideal, increasing, and `∪ I_n = E`. Every `x≼y` lies in some `I_n`, and `[x,y] ⊆ I_n`, so intervals are finite. The converse follows from (1) since each element appears in some stage and each stage is finite. (3) The cofinal sequence from Theorem 5 is cofinal; `↓p_n` is finite by PF and `P = ∪ ↓p_n`. If infinite, no top by Prop. 3(6), so choose strictly increasing subsequence; the union has no terminal event. (4) Any nonempty downset of `Z` is infinite. ∎

*Assessment.* Theorem 7 makes precise the sense in which countable past-finite causal fabrics are "compact" and glue from finite stages. It does **not** assert a unique or canonical gluing: the exhaustion depends on the enumeration, and the cofinal sequence is one among many. Uncountable PF fabrics (Theorem 6) are directed unions of finite ideals but not of an ω-chain. This is a gluing theorem, not a uniqueness or geometry-forcing theorem.

---

## 4. Bounded-interface finite rule systems and asymptotic constraints

### 4.1 A clean model and the automatic past-finiteness lemma

A **bounded-interface local rule frame** consists of a set of rule schemas; each rule has a finite left interface `L_r` and finite right interface `R_r` (overlap allowed), and an event is an application of a rule to finitely many item-occurrences. The direct predecessors of an event are the producer events of the consumed item-occurrences. We assume every occurrence has at most one producer and every rule application has finitely many inputs and outputs; items may be read many times unless a linear-use condition is imposed. "Finite interface" here is an algebraic condition, not a metric or causal-locality condition; a two-occurrence pattern can match arbitrarily distant items unless the left side is connected or a neighbourhood is supplied (cf. [W1 A4 §4.2]).

### Proposition 5 (past-finiteness of actual finite-stage histories)

Let `H` be a history whose event set is well-founded in derivation order, generated from finitely many initial occurrences, in which every event has finitely many direct predecessors. Then every event has finite causal past. Consequently `H` is LF, no event lies above an infinite ascending chain, and no event can act as a terminal limit of an infinite history.

*Proof.* Strong induction on the well-founded occurrence order. An event's direct predecessors are finitely many earlier events; by induction each has finite past; a finite union of finite sets plus the event is finite. LF and the no-limit conclusions follow from Propositions 1 and 3. ∎

**Important qualification.** Proposition 5 is a statement about an *actual derivation history*, with distinct occurrences. It is false after gluing alternative histories into a possibility fabric: the parallel fan of Proposition 2(1) and the merged-top binary tree of Proposition 2(2) are quotients/gluings of finite-fan-in derivations, and fail LF because a single event in the quotient has infinitely many alternatives in its past. Whether such quotients are admissible objects (disjunctive causation/conflict semantics) is a modeling decision, not a consequence of local rule finiteness.

### 4.2 Finite-interface recurrence (single-interface asymptotic constraint)

**Proposition 6.** Suppose a history is a single chain `e_0 ≺ e_1 ≺ ...` with each event carrying an interface state `q_n ∈ Q`, `Q` finite, and the local rule is a deterministic map `q_{n+1} = δ(q_n)`. Then `(q_n)` is eventually periodic with preperiod plus period at most `|Q|`. If `δ` is acyclic, every chain from a given state has length `< |Q|` and the fabric terminates. A bi-infinite history indexed by `(Z,<)` exists iff the functional graph of `δ` has a cycle; if a cycle exists, the periodic bi-infinite history `(e_n)_{n∈Z}` with `e_n ≺ e_{n+1}` and `q_{n+1}=δ(q_n)` is a valid fabric with LF, bounded cover valency 2, no initial event and no terminal event.

*Proof.* Pigeonhole. For the bi-infinite statement, iterate `δ` around a cycle in both directions; all intervals are finite and linear. ∎

*Witnesses.* The two-state rule `a → b`, `b → a` admits the periodic bi-infinite history `... ≺ e_{-1} ≺ e_0 ≺ e_1 ≺ ...` with alternating states, despite having finitely many states and finite interface. It is LF and has bounded cover valency 2, but is neither PF nor FF. Thus finite rule systems do not force an origin or a terminal event; and an infinite causal history does not imply generativity (cf. [W1 A4 §4.3, rows 3–4]). Conversely, if the state graph has no cycle, no infinite history exists at all.

**Counterexample 7 (infinite local interface breaks compactness).** Let the fabric be `(N,<)`, each event labelled `q_n ∈ N`, with the finitary local constraint `q_{n+1} = q_n − 1` (rule interface: one integer; rule: decrement). Every finite causal interval `[i,j]` admits a consistent labelling (choose `q_i > j − i`). But there is no global labelling: any `q_0` forces `q_n = q_0 − n < 0` for `n > q_0`. The same example on `(Z,<)` shows every finite subset of constraints is satisfiable while the whole fabric has no section. The rule is finite-interface and finitely specified; the failure is the non-compact (discrete infinite) local state space. This is the order-theoretic form of non-compactness in constraint satisfaction (contrast the finite-domain CCT in Theorem 8).

### 4.3 Tail/asymptotic constraints not visible in any finite causal diamond

**Counterexample 8 (infinitary/cofinal constraint).** Let `(N,<)` carry binary labels `x_n ∈ {0,1}`, with local constraints `x_n = 1` for all `n`, and an admissibility condition `FIN`: "only finitely many `x_n` equal 1" (equivalently, "the history is eventually not 1"). Every finite causal diamond satisfies all local constraints and `FIN` (a finite diamond has only finitely many events), and every finite subset of the local constraints plus `FIN` is satisfiable. Yet there is no global labelling: the local constraints force all `x_n = 1`, violating `FIN`. 

This is a genuine **asymptotic obstruction**: it is invisible in every finite interval and can only be stated at the cofinal/infinite boundary. It is not a counterexample to finite-domain compactness (Theorem 8), because `FIN` is not a finitary constraint. In a possibility-fabric reading, it corresponds to an infinite history with no terminal event whose global admissibility is not determined by any finite stage.

### 4.4 Countable directed consequence for finite rule systems

A finite or countable family of rules, applied from finitely many initial occurrences by finite stages, yields a countable event set, and by Proposition 5 a PF fabric. Therefore:

- If such a fabric is upward-directed, Theorem 7(3) gives a cofinal sequence of finite principal ideals: the whole infinite history is a directed colimit of finite causal fabrics, with no terminal limit event if infinite.
- If it is not directed, no cofinal history exists even though the fabric may be a directed union of finite ideals; different branches need not merge.
- The uncountable obstruction of Theorem 6 cannot arise from a countable finite-rule system, but can arise from a possibility fabric whose events are arbitrary finite subsets of an uncountable parameter set (e.g. all finite "observations" drawn from an uncountable state space).

---

## 5. Global sections: compactness theorem and its boundary

### Theorem 8 (finite-valued constraint compactness; Cowen CCT)

Let `E` be any set of events, and for each `e ∈ E` let `A_e` be a finite set of local values. Let `{R_i}_{i∈I}` be constraints, each involving finitely many variables (events) and each a finitary relation on the corresponding finite value sets. If every finite subset `W ⊂ I` of constraints is satisfiable, then the whole family is satisfiable; i.e. there is a global assignment `x : E → ⋃ A_e` satisfying every `R_i`.

*Evidence.* This is the Constraint Compactness Theorem of Cowen (1998), Theorem 3.1, p. 99 (variables range over finite subsets of `D`; satisfiability of every finite `W ⊂ I` implies satisfiability of the whole conjunction). Cowen proves BPI ⇒ CCT (Theorem 3.4, p. 100) and CCT ⇒ BPI (Theorem 3.5, p. 101), so CCT is equivalent over ZF to the Boolean Prime Ideal Theorem; in particular it is not a theorem of ZF alone. A standard tree compactness proof applies when the domains are finite: the set of global assignments is a product of finite discrete spaces, hence compact by Tychonoff/BPI, and each constraint is clopen.

**Consequence 9 (every obstruction has a finite witness).** In a fabric whose local event values are finite and whose local constraints are finitary, any failure of a global section is witnessed by a finite set of local constraints that is already jointly unsatisfiable. Equivalently, no genuinely infinite obstruction exists in this class: if every finite set of constraints is jointly satisfiable, the whole fabric is. In particular, for a countable increasing exhaustion `E_0 ⊆ E_1 ⊆ ...` of an LF fabric by finite regions, with each local constraint contained in some region, joint satisfiability of every stage implies a global section.

**Qualification for sheaf/patch language.** Theorem 8 is about satisfying a set of constraints on one global assignment, not about choosing a compatible family of sections on a cover. The hypothesis is *joint* satisfiability of every finite set of constraints, not mere separate satisfiability of each patch: in the triangle of [W1 C3 §2.1], each pair relation is nonempty, so each two-variable patch separately has a local section, while the full three-constraint instance is already jointly unsatisfiable — a finite witness, consistent with CCT. If the semantics demands a compatible family with *prescribed* local sections, or *maximal* configurations, the hypotheses of CCT must be checked separately; maximality is not finitary.

**Boundary counterexamples.** The conclusion fails when any finite-domain/finitary hypothesis is dropped:

1. **Non-compact local values:** Counterexample 7 (`q_{n+1}=q_n−1` on `(N,<)` or `(Z,<)`): every finite constraint subset satisfiable, no global section; local domains are `N`, not finite.
2. **Infinitary/cofinal constraint:** Counterexample 8 (`x_n=1` plus `FIN`): every finite subset satisfiable, no global section; the constraint set is not finitary.
3. **Non-BPI setting:** in ZF without BPI, even finite-domain compactness can fail (Cowen Theorem 3.5); the finite-witness property is the set-theoretic content being used.

**C3 connection.** In finite-domain finitary fabrics, the Čech/homological obstructions of [W1 C3 §2.3] are necessarily detected on a finite subcover/instance; an infinite cover cannot create a new obstruction class of this finitary type (it may, of course, create an infinite *family* of finite obstructions). Nonzero `H^1` classes that are not finitely witnessed require non-finite coefficients or non-clopen, non-finitary constraints.

---

## 6. Summary of the angle's results

1. **LF is interval finiteness, not past-finiteness.** It implies local links exist and causal order is cover-generated (Prop. 1–2), but allows infinite pasts of type `ω*`, infinite fans, and maximal events with infinite past; the converse "cover generation ⇒ LF" fails via the parallel fan.
2. **No terminal limit events in LF.** No event lies above an infinite strictly increasing sequence; every maximal chain below an event is finite or `ω*`. Adjoining a top above a ray breaks LF. Infinite open histories (`(N,<)`, `(Z,<)`, `N×N`, binary tree, `P_fin(N)`) have no terminal event and need none.
3. **Compactness/cofinal theorems need explicit branching and cardinality hypotheses.** UFB + unbounded height ⇒ infinite chain (König, Thm 4); unbounded height without UFB gives a counterexample. Countable + directed ⇒ cofinal ω-chain (Thm 5); directed + PF uncountable fails (Thm 6). Countable PF ⇔ union of a chain of finite ideals (Thm 7), the finite-stage gluing theorem.
4. **Finite causal pasts, LF, bounded cover degree, bounded comparability degree are genuinely distinct.** PF ⇒ LF; bounded comparability degree ⇒ LF; bounded cover degree does not imply LF even with links everywhere; finite pasts can have unbounded size and antichain width; LF+PF+bounded cover degree does not force an infinite chain.
5. **Finite-interface finite rule systems are automatically PF/LF only for actual histories, not arbitrary possibility-fabric gluings.** Finite interface + finite local state gives eventual periodicity along a single interface and permits rootless bi-infinite histories (`a↔b`); infinite local state breaks compactness (decrement counter); cofinal/infinitary admissibility conditions are invisible in finite diamonds (Counterexample 8).
6. **For finitary finite-valued local constraints, every global-section obstruction is finite** (Cowen CCT, Thm 8); unbounded/local-finiteness assumptions are not even needed. Genuine infinite obstructions require non-compact local domains, infinitary/cofinal constraints, or a non-finitary maximality/compatibility semantics. This sharply bounds the "obstruction to global sections" program of C3 in the infinite setting.

---

## 7. Scope limits, open questions, and relation to Wave-1

**Scope.** Everything above is for a single classical poset of event occurrences. Wave-1 (A1/A2/A4/C3) already argued that a single conflict-free poset is not the default fabric. The following extensions are open in this angle:

- **Conflict, disjunctive causation, possibility fabrics.** The counterexamples of Proposition 2(1)–(2) show why gluing alternative histories can break LF; a general theory needs an explicit semantics for which past occurrences are unified, and whether intervals are intervals of occurrences or of a possibility family. Compactness for configuration structures with infinitely many conflicts/maximality conditions is not covered by Theorem 8 (maximality is not finitary).
- **Non-classical/indefinite-order boundaries.** The compactness, cofinality, and finite-witness theorems assume Boolean actual events; whether analogous finite-witness theorems survive sheaf/process-matrix semantics with empty global sections is Wave-2 open problem 4 and is not resolved here.
- **Uncountable causal fabrics.** Theorem 6 gives a clean uncountable PF/LF directed poset with no cofinal chain, but no characterization of when an uncountable fabric has a cofinal chain; this requires cofinality/cardinal hypotheses beyond this report.
- **Categorical/domain-theoretic unification.** The finite-ideal gluing of Theorem 7 suggests a category of finite causal fabrics with ideal embeddings whose ind-completion contains countable PF fabrics; whether this gives a useful framework for infinite causal sets/event structures (and how it relates to the causal-set sample space `Ω_g`, [Surya 2019 §6.1]) is left open.
- **Asymptotic constraints and generativity.** Counterexample 8 shows that cofinal admissibility conditions can make every finite stage realizable and the limit unrealizable. Whether a non-vacuous generativity predicate should include such tail conditions — and if so, whether it can be verified by local/embedded observers — connects directly to Wave-2's generativity workstream.

**Relation to earlier reports.** This report reuses and sharpens: A1 §2.2's LF/PF/bounded-valency separations (especially `N∪{∞}`, star, `(Z,<)`, `N×N`) by adding the link-existence, cover-generation, reverse-well-ordering, parallel-fan, merged-tree, and uncountable-cofinal-chain results; A4 §4.1–4.2's distinction of LF, bounded valency, and finite interface; C3's triangle/H¹ obstruction, now placed inside the finite-witness theorem; and H4's covering/non-identifiability theme, which is orthogonal (it concerns recoverability of geometry, not existence of global sections). No geometry-forcing or generativity necessity claim is made.

---

## 8. Primary-source and prior-art ledger

Evidence labels: **[P]** primary source inspected during this angle; **[A]** abstract/secondary/search lead only; **[W1]** Wave-1 internal report (not an external primary source); **[D]** derived here with proof.

- **[P]** S. Surya, "The causal set approach to quantum gravity," *Living Reviews in Relativity* 22 (2019), arXiv:1903.11544v2, DOI 10.1007/s41114-019-0023-1. Inspected HTML full text, §3 "The causal set hypothesis": causal set = acyclic, transitive, **locally finite** partial order with `|I[x,y]| < ∞` (exclusive interval). Inspected §6.1: classical sequential growth uses sample space `Ω_g` of **past finite** countable causal sets; §6.2 uses past-finiteness to define stem sets. Distinction LF vs PF is explicit and is the external anchor for Proposition 3(1) and Theorem 7(4). (Page numbers unavailable in HTML version; section numbers given.)
- **[P]** R. Cowen, "A compactness theorem for infinite constraint satisfaction," *Reports on Mathematical Logic* 32 (1998), 97–107. Inspected full PDF. Abstract: CCT equivalent to BPI. Theorem 3.1, p. 99: if every finite `W ⊂ I` is satisfiable then the whole infinite conjunction of finitary constraints over finite domains is satisfiable. Theorem 3.2 (equivalent formulation) p. 99; Theorem 3.4 p. 100 (BPI implies CCT); Theorem 3.5 p. 101 (CCT implies BPI, even for binary 3-valued or ternary 2-valued relations); Theorem 3.6 p. 101 (binary 2-valued restriction weaker, 2-SAT). Anchor for Theorem 8 and the finite-witness consequence.
- **[A]** P. Jipsen, *Residuated frames for substructural logics, Part I* (SYSMICS Summer School, 2018), slide 9: "interval-finite" definition and the exercise "A poset is interval-finite iff the covering relation is the smallest binary relation such that the transitive closure is `≤`." Search lead/fetched PDF; used only to note that the cover-generation implication is standard. The proof of the direction used (LF ⇒ cover generation) and the refutation of the converse are **[D]** here (Proposition 2(1)).
- **[A]** Winskel's prime event structures "principle of finite causes" (`[e]` finite for every event `e`), as cited in [W1 A1 §2.1] with van Glabbeek–Plotkin (2009) §4.5–4.6; search lead [Winskel, CJVision notes p. 4]. Not independently fetched as a primary source in this pass; the mathematical content used is only the definition of PF, which is self-contained here. Do not cite this report as primary evidence for Winskel's exact axiom numbering.
- **[A]** König's lemma: standard; search lead [Penn logic notes, Theorem 3.13]. The proof of Theorem 4 is given directly and does not rely on an unverified page-specific statement.
- **[W1]** A1 (posets/events) §2.1–2.3: LF/PF separations, `N∪{∞}`, star, `(Z,<)`, binary tree, `N×N`, linear extensions; A2 §§1–3: event structures/configuration structures and finite-cause axiom; A4 §4.1–4.2: LF vs bounded valency vs finite interface, pure duplication, distance-matching rule, finite-state obstruction; C3 §2.1–2.3: triangle, BFMY acyclicity, Čech `H¹` and its incompleteness; H4 §3.4: covering fibres and non-identifiability of base.

**Novelty assessment.** The compactness theorem is Cowen's; the tree lemma is König's; LF/PF/bounded-valency separations and the `N∪{∞}` limit event are in A1/Surya. The additions in this angle are the explicit link-existence and reverse-well-ordering corollaries (Prop. 1), the parallel-fan and merged-tree counterexamples (Prop. 2), the comparison with comparability degree and unbounded pasts (Prop. 3), the cofinal-chain/finite-stage gluing characterization (Thms 5–7) with the uncountable obstruction, the finite-interface recurrence and its two boundary counterexamples (Props. 5–6, Counterexamples 7–8), and the finite-witness consequence for global-section obstructions (Thm 8 + Cons. 9). These are elementary-to-moderate and are offered as sharp boundary statements, not as literature-first claims.

---

## 9. References (exact bibliography)

1. S. Surya, "The causal set approach to quantum gravity," *Living Reviews in Relativity* 22 (2019), 1–78. arXiv:1903.11544v2 [gr-qc]. DOI: 10.1007/s41114-019-0023-1. URL: https://arxiv.org/abs/1903.11544v2.
2. R. Cowen, "A compactness theorem for infinite constraint satisfaction," *Reports on Mathematical Logic* 32 (1998), 97–107. URL: https://rml.tcs.uj.edu.pl/rml-32/cowen.pdf.
3. P. Jipsen, "Residuated frames for substructural logics, Part I," SYSMICS Summer School, Les Diablerets, 22–26 August 2018, slide 9. URL: https://math.chapman.edu/~jipsen/summerschool/JipsenResiduatedFrames20180823newPart1.pdf.
4. G. Winskel, notes on event structures / CJVision (search lead only; not used as primary evidence). URL: https://www.cl.cam.ac.uk/~gw104/CJVision-Revised.pdf.
5. Wave-1 internal reports: `notes/computation_as_spacetime/wave1/A1-posets-events.md`, `A2-nets-categories.md`, `A4-rewriting-foundations.md`, `C3-sheaves-joins.md`, `H4-nonidentifiability.md`.

---

*No proofs are claimed beyond the hypotheses stated. The report deliberately does not claim necessity of any spacetime geometry or any quantum/gravity interpretation; those require the additional axioms and cost models discussed in `DIRECTION.md` and the Wave-1 synthesis.*
