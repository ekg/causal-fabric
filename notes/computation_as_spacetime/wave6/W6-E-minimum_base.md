# W6-E — General Minimum Base, Anchored Configuration Fibrations, and Observer Recoverability

*Wave-6 theory + exact-lab note, Computation as Spacetime, lane W6-E.
Read `DIRECTION.md` in full, `WAVE6_BRIEF.md`, Wave-3 `T6_objects_schema_fibration.md`,
Wave-4 `T7_schema_fibration_conflict.md` and `R7_conflict_coverings.md`,
Wave-1 `G1-observer-substructure.md`, Wave-2 `T5_observer_bootstrapping.md`,
and Wave-3 `T2_conflict_generativity.md` before acting. Only new files under
`notes/computation_as_spacetime/wave6/` and
`experiments/computation_as_spacetime/wave6/W6_E_minimum_base/` were created;
no prior file modified; no commit. Time-bounded pass; one exhaustive search
was terminated by the supervisor and is recorded honestly as incomplete.*

**Evidence labels.** **[D]** definition, proof, derivation or counterexample
of this note; **[C]** exact finite computation committed in
`experiments/computation_as_spacetime/wave6/W6_E_minimum_base/results.json`
and checked by `check_results.py` and `test_minimum_base.py`; **[P]** primary
source fetched and read in this pass (locators in §9); **[W1]–[W4]** prior
internal result read here; **[OPEN]** unresolved. Finite search results are
bounded; no all-parameter claim is made from them. No physical,
quantum-gravity, dimensional, selection or novelty claim is made.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what structure a causal fabric
   must carry for sustained, generative computation, separating observable
   behaviour, causal realization, and geometric/mathematical representation,
   and separating existence in the fabric from observer accessibility. W6-E
   addresses the quotient/minimum-base question for **general finite event
   structures with conflict, branching and flow/disjunctive causes**: when is
   a fabric a proper/anchored cover of a smaller fabric, when (if ever) is the
   base unique or least, what obstructs covering, and what can an embedded
   observer recover from its local history? No global clock, foliation,
   metric, lattice, coordinate or supplied observer frame is used.
2. **Alternatives and assumptions held open.** Carriers: (i) finite poset
   event structures `(E, Conf, λ)` with coherent prefix-closed families of
   finite labelled posets (covers prime, asymmetric, flow/bundle models and
   the rooted conflict fabrics B, P, V of T7/R7); (ii) set-only rooted
   configuration structures as the weak specialization; (iii) prime conflict
   fabrics `(E, <, #, λ)` with hereditary conflict as a subclass. Lifting
   notions: existential (foldings), unique *extension* lifting anchored at a
   nonempty configuration (ACF, this note), unique *prefix* lifting (rigid
   maps of Paquet–Winskel), order/conflict fibrations. Properness: weak
   history-profile equality inside fibres (T7/R7 "proper"), stronger
   history-poset isomorphism, and labelled history-surjectivity onto the base
   are kept distinct. "Minimum" (least cardinality) and "minimal/prime"
   (no nontrivial base) are kept distinct. Observer architectures: event-local
   records factoring through the principal-history profile vs multi-event /
   global-boundary architectures; resource bounds are not added here.
3. **What counts as advance, boundary or failure.** Advance: a general
   configuration-fibre invariance theorem for ACFs; exact separation of
   event fibres from configuration fibres; exact split-cover witness showing
   ACF/properness does not imply history-surjectivity; bridge theorem to
   event-local observer records with explicit hypothesis; correction of the
   minimum-vs-minimal base reading of T7/R7. Boundary: event-fibre constancy
   fails (graph-covering intuition does not transfer); proper least-cardinality
   base uniqueness remains open; conflict-monotone lifting is extra structure;
   no counterexample in bounded search. Failure: importing Boldi–Vigna
   connected-covering constant fibre at event level; calling non-uniqueness of
   prime bases "non-uniqueness of minimum base"; assuming ACF automatically
   makes covers history-indistinguishable to an observer.
4. **Avoiding proxy progress.** Base-table counts, family counts and test
   counts are evidence for exact finite claims only. The load is carried by the
   definitions, the configuration-fibre invariance proof, the minimum/minimal
   distinction, the two exact counterexamples, the observer bridge with its
   non-automatic hypothesis, and the honest bounded scope.
5. **Unresolved and possible redirection.** General least-cardinality proper
   base uniqueness/minimality; strong properness; conflict-aware fibration
   conditions; observer recovery with multi-event boundaries and resources;
   infinite/locally finite PES; full n=3/all-size and n=4 searches are
   incomplete. These redirect toward class- and architecture-indexed statements
   rather than a single intrinsic "minimum base" schema.

---

## 1. Exact definitions

**[D1] (Finite labelled poset event structure, PES; after Baldan–Raffaetà
Def. 1–2 p. 4 [P]).** A finite labelled poset event structure is
`S = (E, Conf(S), λ)` where `Conf(S)` is a nonempty coherent prefix-closed
family of finite labelled posets on subsets of `E`, and `E = ⋃_{C∈Conf(S)} C`.
- A **configuration** `C = (S_C, ≤_C)` is one possible history; all events
  remain in `E`, including conflicting alternatives. There is no selected
  actual history.
- **Prefix order:** `C1 ⪯ C2` iff `C1 ⊆ C2` and for all `x∈C1, y∈C2`, if
  `y ≤_{C2} x` then `y ∈ C1` and `y ≤_{C1} x`.
- **Coherence:** every subset of `Conf(S)` whose elements are pairwise
  compatible (have an upper bound in `Conf`) has an upper bound in `Conf`.
- **Local order** `≤_C` may vary with `C`; an event set can in principle carry
  several local orders.
- **Principal history:** `C[x] = {y∈C : y = x or y ≤_C x}` with restricted
  order; `Hist_S(x) = {C[x] : C∈Conf(S), x∈C}`.
- **Derived conflict:** `x #_S y` iff no configuration contains both. It is
  symmetric and irreflexive but need not be hereditary (W2 B and W3 P give
  witnesses).
- **Special cases.** Prime conflict fabrics (hereditary symmetric conflict,
  local orders = restricted global causal order); asymmetric event structures
  (local order = transitive closure of restricted asymmetric conflict);
  flow/bundle structures with disjunctive causes [P: Def. 6–11 pp. 6–9].
  The rooted branching fabrics `B_hub, P_hub, V` of T7/R7 are PESs.

No metric, dimension, spatial lattice, global clock, foliation, event labels
beyond the declared `λ`, or coordinates are assumed.

**[D2] (Anchored configuration fibration, ACF).** Let
`P = (E_P, Conf_P, λ_P)` and `B = (E_B, Conf_B, λ_B)` be PESs and
`p : E_P → E_B` a surjective map. Then `p` is an **anchored configuration
fibration (ACF)** if:

- **A1 (strong configuration morphism).** `λ_B(p(x)) = λ_P(x)`; for every
  `C∈Conf_P`, `p` is injective on the event set of `C`, and `p(C)` with the
  induced local order `p(x) ≤ p(y) ⇔ x ≤_C y` belongs to `Conf_B`.
- **A2 (order well-definedness).** If `p(C) = p(C')` as event sets, the
  induced local orders on that set agree. (This lets `Conf_B` be determined
  unambiguously by images; cf. [P: Def. 13 p. 10; strong morphism].)
- **A3 (base coverage).** `p(E_P) = E_B` and every `D∈Conf_B` equals `p(C)`
  for some `C∈Conf_P` (as labelled posets).
- **A4 (anchored unique extension lifting, UEL).** For every **nonempty**
  `C∈Conf_P` and every one-event base extension
  `D = p(C) ∪ {b} ∈ Conf_B` whose local order restricted to `p(C)` equals
  that of `p(C)`, there is a **unique** `e ∈ E_P \ C` with `p(e)=b` and
  `C ∪ {e} ∈ Conf_P` whose image as a labelled poset is `D`.

The anchoring at nonempty `C` is essential: the empty configuration may have
several lifts of a base singleton. The **weak (set-only) ACF** drops local
orders and A2, retaining event-set injectivity, event-set coverage and UEL on
sets. Note: UEL is **unique extension lifting**, unlike Baldan–Raffaetà
foldings, which lift existentially [P: Def. 15 p. 10, Lemma 17 p. 11], and
unlike Paquet–Winskel rigid maps, which give unique **prefix** lifting of
configurations [P: Lemma 2.3 p. 3].

**[D3] (Properness and history-surjectivity).**
- **Weak proper (history-profile proper, T7/R7).** For all `x,y∈E_P` with
  `p(x)=p(y)`, the sets `Hist_P(x)` and `Hist_P(y)` have the same set of
  root- and label-preserving isomorphism classes (labelled or unlabelled as
  declared). Implemented in the lab as A5; R7's "proper" counts are the
  label-forgetting version.
- **Strong proper.** There is an isomorphism of the rooted history systems
  `(Hist_P(x), ⪯)` and `(Hist_P(y), ⪯)` preserving principal histories,
  labels and prefix order. This is suggested by Baldan–Raffaetà's remark that
  unique minimal quotients might be recovered by requiring foldings to
  "preserve and reflect histories" [P: pp. 15–16]; not implemented here;
  **[OPEN]**.
- **History-surjective.** For every `x∈E_P` and every labelled principal
  history `H∈Hist_B(p(x))`, there is `K∈Hist_P(x)` with `p(K) ≅ H`
  (root/label-preserving). This is **not** part of ACF or weak properness; W3
  gives an exact obstruction.

**[D4] (Base, minimum, prime/minimal).** A **base** of `P` is a PES `B`
admitting an ACF `p:P→B`. A base `B` is **prime (proper-prime)** if its only
base is itself up to isomorphism. A **minimum base** is a base of least event
cardinality. A **minimal base** in the Boldi–Vigna sense is a base that is
prime. These two notions coincide for graph fibrations [P: Thm. 4.3 p. 18 but
not in general; they must not be conflated here (Theorem 3).

**[D5] (Event-local history observer architecture).** An architecture `α_H`
records at an event `x` a value `r_x = f([Hist_P(x)])` depending only on the
labelled isomorphism class of the principal-history profile (a special case
of the Wave-1 G1 accessible-view/record framework, with access restricted to
the principal history family of one boundary event). Multi-event or global
boundary architectures are not covered by this definition.

---

## 2. General theorem: configuration-fibre invariance

> **Theorem 1 (ACF configuration-fibre invariance) [D, C].** Let
> `p : P → B` be an ACF (conditions A1–A4; no properness assumed, finite or
> infinite event set with finite configurations). For base configurations
> `D, E ∈ Conf_B` with `D ⪯ E` and `D` nonempty, define
> `Fib_P(D) = {C∈Conf_P : p(C) = D}` (as labelled posets). Then:
> 1. the restriction map `ρ_{D,E} : Fib_P(E) → Fib_P(D)`,
>    `C ↦ C|_D := {x∈C : p(x) ∈ D}` with restricted order, is a well-defined
>    bijection;
> 2. in particular, `|Fib_P(D)| = |Fib_P(E)|` for all nonempty `D ⪯ E`;
>    the cardinality of configuration fibres over nonempty base configurations
>    is constant on each connected component of `(Conf_B \ {∅}, ⪯)`;
> 3. for every `C∈Conf_P` over `E` and every nonempty `D ⪯ E`, `C|_D` is the
>    unique prefix of `C` over `D`; and every `C_D∈Fib_P(D)` extends uniquely
>    to a configuration in `Fib_P(E)`.

**Proof.** (1) Let `C∈Fib_P(E)`. By A1, `p|_C : C → E` is an isomorphism of
labelled posets. Since `D ⪯ E`, the preimage `C|_D` is downward closed in
`≤_C` and its restriction order equals the local order of `D`; being a prefix
of `C`, it belongs to `Conf_P` by prefix closure. Thus `ρ_{D,E}` is
well-defined and maps into `Fib_P(D)`. It is injective because `C` and `D`
determine `C|_D` uniquely as a subset of `C` only after C is known; to prove
bijectivity, construct an inverse. Let `C_D∈Fib_P(D)`. Choose a maximal chain
of prefixes `D = D_0 ⪯ D_1 ⪯ … ⪯ D_k = E` adding one event at a time; such a
chain exists because configurations are finite posets (take a linear
extension of `E \ D` and use prefix closure). We lift inductively. `C_0=C_D`
is nonempty because `D` is nonempty. At step `i`, given `C_i∈Fib_P(D_i)` with
`p(C_i)=D_i`, the extension `D_{i+1}=D_i∪{b}` is a one-event base extension
whose restricted order on `D_i` is that of `p(C_i)`. By A4 (UEL) there is a
unique `e∈E_P\C_i` with `p(e)=b` and `C_i∪{e}∈Conf_P` mapping to `D_{i+1}`.
Set `C_{i+1}=C_i∪{e}`. Iteration yields `C_E∈Fib_P(E)` with
`ρ_{D,E}(C_E)=C_D`, since the added events at steps `1..k` map into
`E\D`. Thus `ρ_{D,E}` is surjective onto `Fib_P(D)`. For injectivity on
`Fib_P(E)`: if `C,C'∈Fib_P(E)` and `C|_D=C'|_D=C_D`, the uniqueness of the
lift at every step of the same chain `D_0 ⪯ … ⪯ D_k` gives `C=C'`.
(2)–(3) are immediate from the bijection and the fact that for each `C∈Fib_P(E)`
the subset `C|_D` is the unique (as a subset) prefix mapping to `D`; any
prefix over `D` has same cardinality as `D` and lies inside the preimage of
`D`, and `p` is injective on it, so it equals `C|_D`. `□`

**Corollary 1.1 (event fibres need not be constant) [C].** In the 3-event to
2-chain ACF of W1 below, event fibres have sizes `2` and `1`, while the
configuration fibres over both nonempty base configurations have size `2`.
Hence Boldi–Vigna Prop. 2.2 ("a covering projection over a connected base has
constant fibre cardinality" [P: p. 8]) does **not** transfer to event fibres
of a connected ACF; the correct ACF analogue is configuration-fibre
invariance. Conversely, ACF yields anchored prefix lifting for nonempty base
configurations automatically (Theorem 1(3)); the anchoring exclusion of `∅`
is indispensable (the unique empty source configuration is the only fibre over
`∅` when `Conf_P` contains a unique empty poset, so the empty fibre count can
never match nonempty ones).

**Note on finite/infinite scope.** The proof uses only that configurations are
finite posets (standard for PES, as in [P: Def. 1–2 p. 4]); no finiteness of
`E_P` is needed. The lab verifies the theorem on finite witnesses only [C];
the infinite statement is symbolic [D].

---

## 3. Properness, history-surjectivity, and the observer bridge

> **Theorem 2 (event-local observer indistinguishability under history-surjective ACF) [D, C].**
> Let `p : P → B` be an ACF.
> 1. For every `x∈E_P` and every `C∈Conf_P` containing `x`, the image
>    `p(C[x])` is a labelled principal history of `p(x)` in `B`, and `p`
>    restricts to a label-preserving poset isomorphism
>    `C[x] ≅ p(C[x])`. Hence `Hist_P(x)` maps into `Hist_B(p(x))`
>    (as labelled isomorphism classes).
> 2. If `p` is **history-surjective**, then every base principal history at
>    `p(x)` is attained at every lift `x` of `p(x)` up to isomorphism; thus
>    `Hist_P(x)` and `Hist_B(p(x))` have the same labelled isomorphism
>    classes. Consequently, for every event-local history architecture `α_H`
>    (D5), the record at `x` in `P` equals the record at `p(x)` in `B`, and if
>    `p` is additionally weak proper, all events in a fibre have the same
>    `α_H`-record. Any property uniformly `α_H`-recoverable on a class
>    containing `P` and `B` therefore takes the same value on `P` and `B`
>    (G1 Prop. 3.3; G1 Thm. 5.5; T5 Prop. 3 pattern).
> 3. **ACF alone does not imply (2).** W3's 5-event split ACF `P_split → B_hub`
>    is weak-proper unlabelled and satisfies A1–A4, yet in the labelled setting
>    `Hist_P(e0) = {r<b<e}` while `Hist_B(e) = {r<b<e, r<c<e}`; labelled
>    history-surjectivity fails at `e0` and `e1`. Under label-forgetting both
>    base histories collapse to one isomorphism class, hiding the failure.
>    A boundary event of `P` whose record reads its labelled history can thus
>    distinguish itself from the base event; an observer record that reads only
>    the unlabelled iso-class set cannot. The non-automatic hypothesis must be
>    declared.

**Proof.** (1) By A1, `p|_C` is an isomorphism of labelled posets onto `p(C)`,
and the image of a principal downset is the principal downset of the image.
(2) is immediate by definition of history-surjectivity and composition with
the architecture readout. (3) is checked exactly in `[C]` (`results.json`
`witness_split`): ACF true, weak proper unlabelled true, labelled proper false,
labelled history-surjectivity false for `e0,e1`; base `Hist_B(e)` has two
labelled 3-chains, each lift has one. For W2's hub cover, a recheck in the
lab's `history_surjective_labelled_all` gives true for all 8 events (matching
R7's corrected labelled-profile statement [W4]). `□`

**Obstruction 2.1 (equal history profile is not a basis for merging) [W4, D].**
In the diamond PES `x < z1, z2 < y` (all four local orders inherited from the
global order), `z1` and `z2` have isomorphic principal histories `x<z1` and
`x<z2`, but they co-occur in the configuration `{x<z1,z2<y}`; merging them
violates A1 injectivity on that configuration. Thus the quotient by equal
local-history profile is not automatically an ACF morphism or base (analogue
of T7 Prop. 11 for the order-fibration view quotient). This is why ACF
minimum-base uniqueness cannot be proved by the graph-fibration route "merge
all equal universal views" [P: Thm. 4.1–4.3 pp. 18].

**Qualification.** Theorem 2 concerns event-local records only. A multi-event
boundary or a protocol able to count source configurations in a fibre can
distinguish a cover from its base (Theorem 1 gives configuration-fibre
cardinality as a global invariant; the empty fibre always counts 1, and the
sheet-swap symmetry of W2 exchanges sheets). Recoverability by every allowed
embedded architecture remains architecture- and resource-dependent (G1 §5–6;
T5 Prop. 7 non-vacuity).

---

## 4. Minimum base, minimal (prime) base, and failure of uniqueness

> **Theorem 3 (weak ACF: non-unique prime bases; unique least base in the hub witness) [C, W4].**
> Let `B_hub` (4 events: root `r`, conflicting branches `b,c`, disjunctive
> consequence `e`) and `P_hub` (8 events) be the Wave-4 T7/R7 conflict cover
> `p(r_i)=r, p(b_i)=b, p(c_i)=c, p(e_i)=e`, and let `V` be the 3-event rooted
> V-poset. Then:
> 1. `P_hub → B_hub` is a proper (weak, unlabelled) poset-ACF; `P_hub` is
>    connected (co-occurrence graph), all event fibres have size 2, and all
>    configuration fibres over nonempty base configurations have size 2 [C].
> 2. In the **weak set-only ACF**, `P_hub → B_hub` and `P_hub → V` are both
>    valid; `B_hub` and `V` are each weak-prime (self-base only) and
>    non-isomorphic (4 vs 3 events). Therefore **minimal/prime bases are not
>    unique**, and the Boldi–Vigna Thm. 4.3 conclusion (all minimal fibrations
>    have the same codomain [P: p. 18]) fails for weak ACF.
> 3. Nevertheless, exhaustive enumeration of all set partitions of the
>    8-event `P_hub` gives weak unlabelled counts: raw
>    `{3:1,4:7,5:9,6:10,7:5,8:1}`, isomorphism classes
>    `{3:1,4:3,5:4,6:5,7:3,8:1}`; the **least-cardinality** weak base is unique
>    (size 3, the class of `V`). Hence T7 Theorem 2's phrase "no minimum-base
>    uniqueness for weak configuration fibrations" is correct only in the
>    *minimal/prime* sense, not for least cardinality in this witness.
> 4. Under the **poset (order-sensitive) ACF with weak properness**
>    (labels forgotten), counts are raw `{4:2,5:3,6:6,7:5,8:1}`, isomorphism
>    classes `{4:1,5:2,6:3,7:3,8:1}`: the unique least-cardinality base has
>    size 4 (`B_hub`); `B_hub` and `V` are proper-prime; `V` is excluded by A2
>    (the configurations `{r0<b0<e0}` and `{r1<b1<e1}` both map to `{0,1,2}`
>    with opposite local orders).
> 5. Label-preserving proper counts from R7 are `{4:1,5:1,6:3,7:3,8:1}` (iso);
>    the lab's `[C]` counts are label-forgetting and must be reported as such.
>    In both readings the least-cardinality base remains uniquely `B_hub`.

**Proof.** Direct construction and exhaustive partition check [C]; the
connectedness, sheet-swap symmetry and coarse properness are verified in W2;
the `V` map and the order obstruction are W4 T7 Theorem 2 / R7 §2.5–2.6. `□`

**Reading.** Two different failure axes must be separated: (a) **primality
uniqueness** (all prime bases isomorphic) fails already for weak ACF; (b)
**least-cardinality uniqueness** did not fail in any witness constructed or
enumerated in this pass. Whether (b) holds for all finite PES under proper
ACF is **[OPEN]**.

---

## 5. Exact finite counterexamples and covering obstructions

### W1 — Event fibres vs configuration fibres (`P_chain3 → B_chain2`) [C, D]

`B_chain2` has events `{a,b}`, configurations `∅, {a}, {a<b}`.
`P_chain3` has events `{x1,x2,y}`, configurations
`∅, {x1}, {x2}, {x1<y}, {x2<y}`. Map `p(x1)=p(x2)=a, p(y)=b`.

- **ACF/proper:** A1 injective on each configuration; A2 images with set
  `{a,b}` all induce `a<b`; A3 coverage: `∅,{a},{a<b}` all attained; A4 UEL:
  from `{x1}` over `{a}` the unique extension over `b` is `y`; from `{x2}`
  the unique extension is the same `y` (each source configuration has one
  lift); no base extensions from `{a<b}` (or from `{x1,y}` etc.). Weak
  proper holds: `Hist(x1)={{x1}}` and `Hist(x2)={{x2}}` are isomorphic; the
  `b`-fibre is a singleton. Labels can be assigned `λ(x1)=λ(x2)=a`,
  `λ(y)=b`, preserving properness.
- **Event fibres:** over `a` size 2; over `b` size 1.
- **Configuration fibres:** over `{a}`, `{x1},{x2}` (2); over `{a<b}`,
  `{x1<y},{x2<y}` (2); over `∅`, `∅` (1). Nonempty configuration fibres are
  equal and the restriction map is a bijection, exactly Theorem 1.
- **Base lattice:** all partitions of 3 events checked; unique least base
  size 2 (`B_chain2`), plus identity size 3.
- **Obstruction:** refutes constant event fibre for connected ACF and shows
  the graph-covering intuition from [P: Prop. 2.2 p. 8] cannot be imported at
  the event level; the correct invariant is configuration-fibre magnitude.
  It also shows "one event per base event" is false even when every base
  configuration lifts as a single configuration: here each base configuration
  has 2 lifts, while base event `b` has only 1 lift.

### W2 — Connected rooted conflict proper cover (`P_hub → B_hub`) [C, W4]

Recall T7/R7: `B_hub` has events `{r,b,c,e}`, configurations `∅,{r},{r<b},
{r<c},{r<b<e},{r<c<e}`; `e` has disjunctive causes `b` or `c`. `P_hub` has
`{r_i,b_i,c_i,e_i : i=0,1}` with four 3-chain configurations
`{r0<b0<e0}`, `{r1<b1<e1}`, `{r1<c1<e0}`, `{r0<c0<e1}` and binary prefixes.
- `p:P_hub→B_hub` is a proper poset-ACF; co-occurrence connected; all event
  fibres size 2; all nonempty configuration fibres size 2; labelled history
  profiles equal base image profiles (R7 [W4]; `history_surjective_labelled_all`
  true in `results.json`).
- Sheet-swap automorphism `i ↦ 1-i` preserves labels and all configurations;
  every event-local history is invariant. Thus **no event-local history
  observer can distinguish the 8-event cover from its 4-event base** or the
  two sheets (Theorem 2(2)).
- **Qualifies T6 Theorem 8 (rooted poset rigidity):** `B_hub` is a rooted
  configuration structure (unique least event `r` in every nonempty
  configuration), yet admits a connected nontrivial proper ACF cover because
  disjunctive reconvergence routes lifts across sheets. T6's rigidity theorem
  is specific to conflict-free order fibrations.
- **Obstruction to naive conflict fibration:** R6's cross-sheet covers (and
  the present `P_hub` derived conflict) are not strong conflict fibrations:
  intra-fibre conflicts appear over a base with no such conflict; R7 found
  `(1,b)#(0,b) ↦ b#b` and 32 ordered derived-conflict pairs in `P_hub`,
  non-hereditary conflict [W4]. ACF is conflict-agnostic (A1–A4 mention only
  configurations/local orders); adding conflict monotonicity/unique conflict
  lifting is a *strict extra condition*, not part of this theory.

### W3 — Split ACF (`P_split → B_hub`): history-surjectivity obstruction [C, D]

`P_split` has 5 events `{r0,b0,c0,e0,e1}`, configurations
`∅, {r0}, {r0<b0}, {r0<c0}, {r0<b0<e0}, {r0<c0<e1}`; map
`p(r0)=r, p(b0)=b, p(c0)=c, p(e0)=p(e1)=e`.

- **ACF:** A1–A4 hold; UEL routes the base extension `{r<b} → {r<b<e}` from
  `{r0<b0}` uniquely to `e0`, and `{r<c} → {r<c<e}` from `{r0<c0}` uniquely
  to `e1`. Base coverage attained. Connected (through `r0`).
- **Fibres:** event fibre over `e` has size 2 (all others 1); configuration
  fibres over every nonempty base configuration have size 1 (Theorem 1
  constant), including the two 3-chain configurations: `{r0,b0,e0}` maps to
  `{r,b,e}` and `{r0,c0,e1}` maps to `{r,c,e}`.
- **Properness/surjectivity separation:** unlabelled weak proper holds
  (`Hist(e0)` and `Hist(e1)` each a single unlabelled 3-chain iso-class; all
  other fibres singletons). Labelled weak proper fails (`Hist(e0)={r<b<e}`,
  `Hist(e1)={r<c<e}`). Labelled history-surjectivity fails at both `e0,e1`:
  base `Hist_B(e) = {r<b<e, r<c<e}` has two labelled histories; no single
  lift carries both. Unlabelled history-surjectivity is true only because the
  two base histories collapse to one iso-class.
- **Minimum base:** exhaustive partitions give exactly two proper bases
  (size 4 = `B_hub`; size 5 = identity), unique minimum `B_hub`.
- **What it refutes:** (i) ACF/UEL does not imply history-surjectivity in the
  labelled setting, so observer indistinguishability requires an explicit
  hypothesis; (ii) a "covering" with configuration fibre 1 can still have event
  fibre 2 and multiple base histories distributed across lifts (routing by
  incompatible lower branches); (iii) weak unlabelled properness is strictly
  weaker than labelled properness and can mask this distribution.

### Obstructing naive uniqueness routes [D, W4]

1. **Equal-history quotient is not a morphism** (Obstruction 2.1; diamond
   `z1,z2` co-occur).
2. **Weak lifting is too coarse:** T7's `P_hub → V` shows weak ACF allows
   non-unique prime bases; A2/local orders rule out `V` (Theorem 3).
3. **Rigid-map/prefix-lifting analogy:** Paquet–Winskel Lemma 2.3 says a rigid
   map of (prime) event structures induces a discrete fibration on the
   configuration poset (unique prefix lifting). ACF gives unique *extension*
   lifting from nonempty configurations (and consequently unique prefix lifting
   by Theorem 1(3)); the reverse implication is not established here, and their
   carrier is prime event structures without variable local orders. No
   transfer of uniqueness theorems is claimed.
4. **Folding uniqueness does not transfer:** Baldan–Raffaetà prove a unique
   minimal hhp-folding quotient for all poset event structures [P: Prop. 23
   p. 12] but explicitly note uniqueness fails for asymmetric/flow subclasses
   when quotients must stay in those subclasses (Fig. 6 p. 16; flow Fig. 5)
   [P: §4.2 pp. 15–16]. Our ACF is stronger than folding (unique lifts), but
   both the carrier and the morphism class differ; no novelty or transfer of
   their theorems is claimed.
5. **Minimum covering bases; prior-art warning:** Boldi–Vigna show that
   uniqueness of minimum *fibration* bases does not extend to minimal
   *covering* bases: Figure 5 gives two non-isomorphic prime coverings with
   the same universal covering [P: pp. 18–19]. W2/W3 are the nearest
   event-structure analogies: covering-like degree is configuration-level,
   while event fibres and histories can split unevenly.

---

## 6. Bounded exhaustive search (exact scope)

All unlabelled PES on `n` events whose **all configurations have size ≤ 2**
(any subset of the three local orders on each pair, with singleton prefixes
and coherence) were enumerated by the lab `[C]`:

| `n` | families checked | PES with non-unique least-cardinality proper poset-ACF base |
|---|---|---|
| 2 | 10 | 0 |
| 3 | 523 | 0 |

For each family all set partitions were tested under poset ACF + weak
properness (unlabelled); in every case a least-cardinality base exists
(identity) and is unique up to target isomorphism. This is a bounded negative
search result only: it does not prove uniqueness for n=3 with size-3
configurations, n≥4, labelled carriers, or strong properness. The full n=3
all-size antichain search and the n=4 size≤2 search were **resource-bounded
and terminated** (exponential enumeration; the supervisor directed
termination). They are recorded as incomplete, not as evidence of no failure.
Earlier exploratory inline checks on smaller subfamilies gave the same zero
failure; the committed lab replaces them with the deterministic n=2/3 scope
above.

---

## 7. Answers, limits, and unresolved questions

**Summary of answers.**
1. **ACF for general conflict/flow finite event structures.** D1–D3 give an
   exact carrier-neutral definition on labelled PES (covering prime, flow,
   asymmetric and rooted branching fabrics), with weak/proper/history-surjective
   variants and explicit A1–A4 hypotheses. No global time, clock, metric or
   lattice is used.
2. **General theorem with complete hypotheses.** Theorem 1: configuration-fibre
   invariance under A1–A4: for nonempty `D ⪯ E`, restriction is a bijection on
   source configuration fibres; configuration-fibre cardinality is constant on
   nonempty prefix-components; anchored prefix lifting follows. This is proved
   symbolically and exact-checked on W1/W2/W3.
3. **Uniqueness/minimality vs failure.** Theorem 3 separates prime/minimal
   bases (non-unique under weak ACF: B and V) from least-cardinality bases
   (unique in both weak and proper readings of the hub witness). No
   counterexample to least-cardinality uniqueness under proper ACF was found,
   analytically or in the bounded search; the general question is open.
4. **Covering obstructions.** Event-fibre constancy fails (W1); history
   surjectivity fails (W3); weak properness is strictly weaker than labelled
   properness; equal-history quotient is not a base (diamond); conflict
   monotonicity is extra (R6/W2); rooted order rigidity does not extend to
   conflict covers (W2).
5. **Bridge to observer recoverability.** Theorem 2: event-local history
   observers cannot distinguish a history-surjective proper ACF from its base
   (W2 hub is the exact positive instance); without history-surjectivity the
   base can have strictly richer profiles than a lift (W3 split). Observer
   architectures with multi-event boundaries or ability to count configuration
   fibres are outside this theorem and may distinguish covers.

**Limits and residual risks.**
- Finite exact results only; infinite/locally finite covering theory and
  minimum bases are not developed (though Theorem 1's proof is pointwise).
- Weak properness implemented as equality of sets of history isomorphism
  classes; the strong history-poset isomorphism variant is not tested and may
  change the base lattice.
- Lab counts for `P_hub` are label-forgetting; label-preserving counts from R7
  are cited [W4] but not included in `results.json`. The lab's `require_labels`
  option exists but was not applied to the hub enumeration because T7's
  published counts are label-forgetting.
- Bounded search covers only n=2/3 size≤2 unlabelled PES; full n=3 and n=4
  were terminated and remain incomplete.
- The conflict/flow carrier is general PES; strong conflict fibrations and
  their obstruction theory are not solved here, only related to R6/R7.
- No primary source was found that defines this exact "anchored configuration
  fibration" with unique extension lifting on general PES; closest prior art
  are graph fibrations [P1], event-structure foldings [P2], rigid maps of
  event structures [P3], and wave-4 T7. No novelty claim is made.

**Unresolved (all `[OPEN]`).**
1. Does every finite PES have a unique least-cardinality proper ACF base? Is
   the minimum proper base always prime? Does any proper (weak or strong)
   framing produce a non-unique least base?
2. Is the intersection/join of proper ACF congruences a proper ACF congruence
   (a lattice of proper bases, as in graph fibrations / hhp foldings)? The
   diamond obstruction suggests not naively.
3. Strong properness: does isomorphism of rooted history systems restore
   coarsest-quotient uniqueness or exclude W3-type splits?
4. Conflict-aware ACF: add conflict monotonicity/unique conflict lifting and
   classify connected covers of conflict fabrics (R6 emergent-conflict
   obstruction).
5. Observer architecture beyond event-local profiles: recoverability of the
   base, sheet identity and configuration-fibre cardinality under bounded
   multi-event/memory architectures; resource tradeoffs.
6. Infinite/locally finite fabrics; asymptotic base theory.
7. Complete n=3 (all configurations), n=4+ exhaustive searches in declared
   classes; labelled and strong-proper variants.

---

## 8. Files and commands

Created (only these):
- `notes/computation_as_spacetime/wave6/W6-E-minimum_base.md` (this note)
- `experiments/computation_as_spacetime/wave6/W6_E_minimum_base/minimum_base.py`
- `experiments/computation_as_spacetime/wave6/W6_E_minimum_base/check_results.py`
- `experiments/computation_as_spacetime/wave6/W6_E_minimum_base/test_minimum_base.py`
- `experiments/computation_as_spacetime/wave6/W6_E_minimum_base/results.json` (written by `minimum_base.py`)
- `experiments/computation_as_spacetime/wave6/W6_E_minimum_base/README.md`

Commands (from the lab directory; all stdlib, deterministic, time-out guarded):

```bash
python3 minimum_base.py          # writes results.json (~3 s)
python3 check_results.py         # independent re-derivation: PASSED
python3 -m unittest -v test_minimum_base.py   # 9 tests: OK (~3.2 s)
```

A short inline check of hub history-surjectivity was also run before adding
the corresponding field to `results.json`; it now appears in
`witness_hub.history_surjective_labelled_all = true`.

No prior file modified; no commit; no staged files.

---

## 9. Primary-source evidence (fetched and read this pass)

**[P1] P. Boldi and S. Vigna, "Fibrations of Graphs," *Discrete
Mathematics* 243 (2002) 21–66; revised PDF dated 24 December 2026, 42 pp.,
`https://vigna.di.unimi.it/ftp/papers/FibrationsOfGraphs.pdf`.** Read:
Def. 2.1 (graph fibration, unique arc lifting at every node) p. 6; Def. 2.2
(opfibration; covering projection = fibration + opfibration) p. 7; Prop. 2.2
(covering projection with connected base has constant fibre cardinality)
p. 8; Def. 4.1 (fibration prime) p. 17; Prop. 4.1 (same fibre ⇒ isomorphic
universal total graphs) p. 17; Thm. 4.1 (existence of prime base) p. 18;
Cor. 4.1 p. 18; Thm. 4.2 (same universal total graphs ⇒ isomorphic prime
bases) p. 18; Def. 4.2 (minimal fibration) p. 18; Thm. 4.3 (all minimal
fibrations share codomain = minimum base) p. 18; Thm. 4.4 (minimum-base
partition algorithm) p. 20; Figure 5 and surrounding discussion pp. 18–19
(two non-isomorphic prime coverings with the same universal covering, so
minimal symmetric covering bases are not isomorphic). Note terminology clash:
Boldi–Vigna call a fibration **proper** iff all fibres are nontrivial (p. 6);
our "proper" is a history-profile condition, unrelated. Pagination is the
revised PDF; journal pages may differ.

**[P2] P. Baldan and A. Raffaetà, "Minimisation of Event Structures,"
arXiv:1907.07042v1 (16 July 2019), 33 pp.; FSTTCS 2019, LIPIcs 150,
30:1–30:15, DOI 10.4230/LIPIcs.FSTTCS.2019.30; PDF
`https://arxiv.org/pdf/1907.07042`.** Read: Def. 1 (family of posets, prefix
order, coherence) p. 4; Def. 2 (poset event structure) p. 4; Def. 3
(history `C[x]`) p. 5; Def. 5 (hhp-bisimulation) p. 5; Def. 6–7 (prime event
structure, configurations) p. 6; Def. 8–9 (asymmetric event structure and
local order) pp. 7–8; Def. 10–11 (flow event structure, disjunctive causes,
configurations) pp. 8–9; Def. 13 (strong morphism) p. 10; Def. 15 (folding)
p. 10; Lemma 17 (lifting criterion) p. 11; Prop. 23 (lattice of folding
equivalences; unique minimal quotient for poset event structures) p. 12;
Lemma 27–Prop. 30 (canonical pes/unfolding) p. 13; Prop. 32 (pes foldings)
p. 14; §4.2 and Fig. 6 pp. 15–16 (asymmetric structures have two minimal
foldings with no join; flow Fig. 5 F1,F2 minimal, F3 fails; remark that
unique minimal folding could possibly be recovered by strengthening foldings
to preserve and reflect histories). Note: abstracts and paper page locators
are as in the arXiv v1 PDF.

**[P3] H. Paquet and G. Winskel, "Continuous Probability Distributions in
Concurrent Games," MFPS 2018 (ENTCS), 13 pp.,
`https://www.di.ens.fr/~hpaquet/mfps18.pdf`.** Read: Def. 2.1 (event
structure `(E,≤,Con)`) p. 2; Def. 2.2 (map of event structures: preserves
configurations and locally injective; **rigid** if `e≤e' ⇒ f(e)≤f(e')`)
p. 3; Lemma 2.3 (rigid map ⇔ induced map on configuration posets is a
discrete fibration: every `y⊆f(x)` has a unique `x'⊆x` with `f(x')=y`)
p. 3; Def. 2.4 (fibred event structure) p. 3. Used as prior art for
configuration-level unique prefix lifting; not the same as our general PES
anchored extension ACF.

**Inherited internal sources read here:** Wave-1 G1 (observer substructure,
Theorems 4.1–4.6, 5.5; open problem 1 asks for causal-fabric fibration /
minimum base); Wave-2 T5 (observer bootstrapping; Prop. 3 view-equivalence,
Prop. 7 non-vacuity); Wave-3 T6 (rooted poset rigidity Thm. 8; 4-crown/8-crown;
minimum base of 8-crown; view-quotient pitfall Prop. 11; conflict duplication
Prop. 12); Wave-3 T2 (configuration structures, disjunctive causes, W6
conflict-branch antichain); Wave-4 T7 (ACF definition; B/P/V conflict cover;
weak vs proper bases); Wave-4 R7 (exact R7 lab counts, past-view code
correction, R6 cross-sheet conflict obstruction, label-procedure counts).
Winskel's original event-structure chapter was not fetched this pass; its
definitions are used through [P2].

---

## 10. Reproducibility note

The lab is deterministic, stdlib-only, reads no repository files, and writes
`results.json` next to `minimum_base.py`. `check_results.py` re-derives the
witnesses and key claims with an independent implementation and exits
nonzero on any mismatch. `test_minimum_base.py` runs 9 unittest cases. The
bounded n=2/3 size≤2 search is exhaustive within the declared scope; the
full n=3 all-size and n=4 size≤2 searches were terminated and are recorded as
incomplete. All numerical statements in this note about base counts, fibre
sizes and history profiles are copied from `results.json` (label-forgetting
unless stated, with R7 label-preserving counts cited separately).

**Post-verification determinism fix (2027-01-02).** The Wave-6 verification
pass found that `derived_conflict_hereditary` iterated a frozenset of
conflict pairs, so the serialized `witness` example field could vary between
producer runs (e.g. `chain2` witness pair order). `minimum_base.py` now
traverses conflict pairs and event names in sorted deterministic order.
Two consecutive producer runs under `PYTHONHASHSEED=1` and `PYTHONHASHSEED=2`
produced byte-identical `results.json` with SHA-256
`00ca3c93ac19459474976f12a34f3e152df56ae0f541b2e218cc741dad494bc0`
(14,353 bytes). `check_results.py` passes and the 9 unittest cases pass. All
witness validity flags, configuration-fibre counts, base tables and
`bounded_search` counts are unchanged; only the deterministic choice of
violating witness triple in `derived_conflict_hereditary` was fixed.
