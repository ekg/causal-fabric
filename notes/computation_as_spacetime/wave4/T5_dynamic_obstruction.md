# T5 — Dynamic Obstruction Theory: A History Presheaf for Continuation, Deadlock, Repair and One-Step Generativity

*Wave-4 Theory lane T5. Timeboxed synthesis (18 min). Labels: `[P]` primary source inspected in this pass, `[D]` derived/proved here, `[P→]` prior lane's primary verification cited as such, `[O]` open/interpretive.*

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what a causal fabric must possess for coherent, *extended, generative* computation, and requires separating observable behaviour, causal realization and representation. Wave-2 T3 left "dynamic obstruction theory" open: static `S_2`/`T_•` closure, conflict order and Čech classes do not distinguish an obstruction to *continuation*, to *deadlock*, to *repair*, or to *joint gluing*. This note defines a finite history/configuration presheaf on which each of these is an exact predicate and proves small separating witnesses.
2. **Alternatives / assumptions.** (i) A single actual history/partial order (declared specialization); (ii) a finite configuration family `C ⊆ 2^E` with no global time, read as the complete possibility fabric; (iii) its trace presheaf `F_C(U)={C∩U:C∈C}` on the Boolean lattice of event subsets (or on a component cover); (iv) a declared viability/task class `T⊆C`; (v) a damaged-history survivor with an unavailable set `D`. All constructions are finite; no clock, metric, lattice, dimension or physical lift is assumed. Infinite boundaries are flagged, not proved.
3. **Advance / boundary / failure.** Advance: exact finite definitions; a separation of branching, deadlock and non-gluing by explicit finite structures; the identity that the `r`-wise join loss `L_r` is the cardinality of ungluable compatible families of the history presheaf on the `r`-component cover, so gluing order `ord` is the minimal locality level at which the presheaf is a sheaf; and an exact amputated-fabric reduction of repair to deadlock. Boundary: a one-step continuation obstruction is *not* open-ended generativity; finite witnesses fail outside closed/cofinal/compact hypotheses (T4). Failure would be treating a scalar branch count, `ρ`, `p(e)` or a cohomology rank as a complete obstruction.
4. **Proxy avoidance.** No scalar "coherence" or "generativity" number is proposed. The content is the exact predicates and the independence of the failure modes, not a count of theorems or witnesses.
5. **Unresolved / redirection.** Open-ended generativity (`CG`/`UA`/`GA` of T1) and encoding-free predicates are untouched; the operator-valued layer is outside this classical-definite note. The presheaf here is set-valued; a general complete group-valued obstruction does not exist (Hardy false positives; T3/T7).

---

## 1. Finite history presheaf and exact dynamic predicates

Let `E` be a finite set of events (tokens; no event labels are assumed intrinsic), and let `C ⊆ 2^E` be a **history/configuration family**: `C` is the complete set of admissible histories. We only require `∅ ∈ C` (rooted); `C` need not be hereditary, finite-complete or conflict-free. Histories are ordered by **admissible extension** `h ⊑ k ⇔ h ⊆ k` (both in `C`); this is an intrinsic partial order, not a global clock.

**Definition 1.1 (history presheaf).** On the finite Boolean lattice `(2^E, ⊆)` define
`F_C(U) := { h∩U : h∈C }`, with restriction `res_{U,V}: F_C(U)→F_C(V)`, `s ↦ s∩V` for `V⊆U`.
This is a contravariant functor (presheaf). Its global sections are `Γ(F_C)=F_C(E)=C`. `F_C` is automatically **separated**: if `h,h'∈F_C(E)` and `h∩U_i=h'∩U_i` on a cover `{U_i}` of `E`, then `h=h'` (sections are literal subsets of `E`).

**Definition 1.2 (task class, extension, deadlock, branching).** Fix a **task/viability class** `T ⊆ C` (histories realizing the required function, record, closure or construction target). For `h ∈ C`:
- **Extension/live**: `Live_T(h) :⇔ ∃k∈T (h⊆k)`. If `s⊆E` is any partial history (possibly `s∉C`, e.g. a survivor), write `Live_T(s)` for `∃k∈T (s⊆k)`.
- **Absolute deadlock**: `Dead_C(h) :⇔ ∀k∈C (h⊆k ⇒ k=h)`, i.e. `h` is inclusion-maximal in `C` (no admissible continuation at all).
- **Sterile deadlock**: `Sterile_T(h) :⇔ ¬Live_T(h)` (extensions may exist, but none reaches `T`). A history with `Dead_C(h)∧h∉T` is a deadlock; a history with `h∈T` and maximal is a terminal success.
- **Branching**: `B_C(h) :⇔ |Max_C(h)| ≥ 2`, where `Max_C(h):={k∈C:h⊆k, k maximal in C}`. A branch `k∈Max_C(h)` is **good** if `k∈T` (or more generally `∃t∈T, k⊆t`, but maximal `k` makes this `k∈T`).
- **Ungluable family (non-gluing)**: for a cover `𝓤={U_i}` of `E` and a compatible family `(s_i∈F_C(U_i))_i` (i.e. `s_i∩U_i∩U_j = s_j∩U_i∩U_j` for all `i,j`), an **amalgamation** is `h∈F_C(E)=C` with `h∩U_i=s_i` for all `i`. Since `𝓤` covers `E`, an amalgamation exists iff `⋃_i s_i ∈ C`, and then it is unique. The family is **ungluable** if `⋃_i s_i ∉ C`.

**Definition 1.3 (repair).** Let `h∈C` be a good history and `D⊆h` a set of destroyed events, with survivor `s=h\D` and available post-damage event set `E\D` (destroyed events are unavailable and cannot be reused). The **amputated family** is `C_{-D}:={c∈C:c∩D=∅}`. A **repair** is `k∈T∩C_{-D}` with `s⊆k`. A **repair obstruction** is the absence of such `k`:
`RepObs(h,D,T) :⇔ ¬∃k∈T (s⊆k⊆E\D)`.

**Definition 1.4 (one-step generative continuation).** Fix a declared predicate `G⊆C` (e.g. histories realizing a new event-token or a new distinction relative to a designated record). A **one-step generative continuation of `h`** is `k∈G` with `h⊂k`; the obstruction is `GenObs_G(h) :⇔ ¬∃k∈G (h⊂k)`. This is deliberately only one step and is *not* a definition of sustained generativity (`CG`/`UA`/`GA`; see §5).

**Proposition 1 (finite exactness).** For finite `E,C,T,G` all predicates above are decidable by finite quantification, and:
1. `Live_T(s)` iff the finite set `T_s:={k∈T:s⊆k}` is nonempty.
2. `Dead_C(h)` iff `Max_C(h)={h}`; equivalently no `k∈C` has `h⊂k` (note: for non-hereditary `C`, testing single-event additions `h∪{e}∈C` is insufficient).
3. `B_C(h)` iff there exist distinct `k_1,k_2∈Max_C(h)`; this is a property of the upward cone `C_{⊇h}` and need not involve `T`.
4. `RepObs(h,D,T)` iff `s` has no `T`-continuation in `C_{-D}`.
*Proof.* Immediate by finite enumeration of `C` (and `T`); the single-event warning follows because `C` need not be hereditary (e.g. `C={∅,{a},{a,b}}`: `{a}` extends to `{a,b}` but `{a,b}` is not obtained by an intermediate configuration if `{a,b}` is the only extension and `b∉C`). ∎

**Fact 2 (separated, not necessarily a sheaf).** On a cover `𝓤`, `F_C` has at most one amalgamation, and has one iff `⋃_i s_i∈C`. Hence `F_C` is a sheaf on `𝓤` iff every overlap-compatible family of traces glues to a configuration. In general it is only separated. This is exactly the behaviour Gogioso–Pinzani prove for the presheaf of causal functions on spaces of input histories: **Theorem 2.30** states it is a well-defined *separated presheaf* (not always a sheaf), and **Proposition 2.33 / Lemma 2.32** characterize when a space admits "solipsistic contextuality", i.e. compatible local causal functions with no global causal function [P: arXiv:2303.07148, Def. 2.22, Thm 2.30, Lem. 2.32, Prop. 2.33; the `Θ_3` example is explicitly shown not to be a sheaf]. ∎

---

## 2. Branching, deadlock and non-gluing are independent

The following finite structures separate the three failure modes. They are not ruled out by any "one scalar measures obstruction" reading.

**Example A (branching without deadlock; branching with a deadlocked branch).**
Let `E={a,b,c,d}`, `C_A={∅,{a},{b},{a,c},{b,d}}`. `C_A` is rooted; it is realized by a pure event structure via the canonical enabling `X⊢Y ⇔ X∩Y=∅ ∧ X∪Y∈C_A` (vGP Theorem 2 [P→: arXiv:0912.4023, Thm. 2 p. 4; Def. 1.1 p. 2, Def. 1.5 p. 4]). `Max(C_A)={{a,c},{b,d}}`.
- Take `T=C_A`. Then `∅` has two maximal continuations (`B_C(∅)` true) and every history is live (every history extends to one of the two maximals, both in `T`): **branching with no deadlock**.
- Take `T_A={{a,c}}`. Then `∅` is still branching and live; `{a},{a,c}` are live; `{b,d}` is maximal and not in `T_A`, so it is an absolute deadlock; `{b}` has a `C_A`-continuation `{b,d}` but none in `T_A`, so it is a **sterile deadlock**. Thus **branching is not deadlock**, although one of its branches can be a deadlock; the deadlock is a property of a branch/history, the branching of the upward cone.
(Verified by enumeration: `Max(C_A)={ac,bd}`; `Live_{T_A}={∅,{a},{a,c}}`.)

**Example B (non-gluing with no branching and no deadlock).**
Let `E={a,b,c,d}`, `C_B={∅,{a,b},{a,c},{b,c},M}` with `M={a,b,c,d}`. `Max(C_B)={M}`, so there is **no branching**; with `T_B={M}`, every history is live, so there is **no deadlock**. Cover `𝓤={U_1={a,b}, U_2={a,c}, U_3={b,c}, U_4={d}}` and sections
`s_1={a,b}`, `s_2={a,c}`, `s_3={b,c}`, `s_4=∅`.
Each is a local trace: `s_1=M∩U_1`, `s_2=M∩U_2`, `s_3=M∩U_3`, `s_4=∅∩U_4`. Overlap compatibility holds (on `U_1∩U_2={a}` both give `{a}`, etc.). Any amalgamation `h∈C_B` would satisfy `h∩{a,b}={a,b}`, `h∩{a,c}={a,c}`, `h∩{b,c}={b,c}`, `h∩{d}=∅`, hence `h={a,b,c}`. But `{a,b,c}∉C_B`; and `M` is excluded because `M∩{d}={d}≠s_4`. Therefore the family is ungluable although every local history is live and the whole fabric has a unique maximal continuation. **Non-gluing is independent of both branching and deadlock.** ∎

**Example C (parity non-gluing with conflict order 3 and all local continuations live).**
Let `R=E_3={(0,0,0),(0,1,1),(1,0,1),(1,1,0)}` on coordinates `1,2,3`, events the literals `e_{i,b}`, and `C=K(R)` the partial assignments contained in a tuple of `R`. Take `T` = the four total even assignments (the maximal configurations). Every partial assignment in `C` extends to an even assignment (flip any unset coordinate), so every history is live and `T` is reached; there is no deadlock. Yet the cover `U_A` = all literals of coordinates in `A` for `A={1,2},{2,3},{1,3}` has sections
`s_{12}={e_{1,0},e_{2,0}}`, `s_{23}={e_{2,0},e_{3,1}}`, `s_{13}={e_{1,0},e_{3,1}}`,
which are overlap-compatible (shared coordinates carry identical values) but whose union is the odd assignment `(0,0,1)∉C`. Thus non-gluing occurs with every local continuation live. The minimal non-face `{e_{1,0},e_{2,0},e_{3,1}}` has size 3, and all its pairs are configurations, so the **conflict order** of the hereditary family `C` is `ρ(C)=3` (definition in §4). `∅` also has four maximal continuations (branching), so Example B remains the sharper witness that non-gluing does not require branching. (Parity `E_3` is T9 (E1); here it is re-read as a history-presheaf obstruction.)

**Example D (repair obstruction is amputated-fabric deadlock, not original deadlock).**
Let `E={x,x',y,y'}`, `C_D={∅,{x},{x'},{y},{y'},{x,y},{x',y'}}`, `T_D={{x,y},{x',y'}}`. Let `h={x,y}∈T_D`, destroy `D={x}`; survivor `s={y}`. The survivor is not deadlocked in the original fabric: `s⊆h∈T_D`, so `Live_{T_D}(s)` holds. A fresh replacement `x'` exists and is itself part of a good history `{x',y'}∈T_D`. Yet no repair exists: every `k∈T_D` with `s⊆k` is `{x,y}`, which reuses destroyed `x`; `{x',y'}` does not contain `s`. In the amputated family
`C_{-D}={∅,{x'},{y},{y'},{x',y'}}`,
the survivor `{y}` is maximal and `∉T_D`, i.e. a **deadlock of the amputated fabric**. The obstruction is the joint compatibility of survivor and replacement (`{x',y}∉C_D`), not resource absence. Hence repair failure is neither original deadlock nor non-gluing of the original fabric; it is exactly deadlock/sterility after amputation. ∎

**Separation table.**

| Predicate | Example A (`T=C_A`) | Example A (`T={{a,c}}`) | Example B | Example C (parity) | Example D |
|---|---|---|---|---|---|
| branching `∃h, B_C(h)` | yes | yes | no | yes (∅: 4 max) | yes (2 max) |
| absolute/sterile deadlock | no | yes (`{b,d}`, `{b}`) | no | no | no in original; `{y}` deadlocked in `C_{-D}` |
| ungluable compatible family | no | no | yes | yes | original no; repaired target fails |
| repair obstruction | — | — | — | — | yes |

---

## 3. Join loss is exactly ungluable-family count; gluing order is the sheaf threshold

Now specialize to a finite relation `R⊆S_1×⋯×S_k` with all coordinate projections nonempty, and let `C=K(R)` be its **literal configuration family**: events `e_{i,s}` (`i∈[k], s∈S_i`); a tuple `x∈R` gives total assignment `h_x={e_{i,x_i}:i=1..k}`; `K(R)={h_x|_A : x∈R, A⊆[k]}`. This is the configuration family used in T7 §3.2. For `A⊆[k]` let `U_A={e_{i,s}:i∈A, s∈π_i(R)}`.

Recall from T9: `J_r(R)={x∈∏_i S_i : ∀A⊆[k], |A|=r, x|_A∈π_A(R)}`, `L_r(R)=|J_r(R)\setminus R|`, and `ord(R)=min{r:J_r(R)=R}` (T9 §1.1; exact finite examples `E_k`, `E_5`).

**Theorem 3 (presheaf gluing = join closure).** Let `1≤r≤k` and let `𝓤_r={U_A : A⊆[k], |A|=r}` be the cover of the event set by all `r`-coordinate blocks. Then:
1. A compatible family `(s_A)_{|A|=r}` of sections `s_A∈F_{K(R)}(U_A)` corresponds bijectively to a full assignment `x∈∏_i S_i` with `x|_A∈π_A(R)` for every `|A|=r`; hence the set of compatible families is in bijection with `J_r(R)`.
2. Such a family has an amalgamation in `F_{K(R)}(E)=K(R)` iff `x∈R`.
3. Therefore the set of **ungluable** compatible families of `𝓤_r` is in bijection with `J_r(R)\setminus R`, of cardinality `L_r(R)`, and
`F_{K(R)} is a sheaf on 𝓤_r  ⇔  J_r(R)=R  ⇔  r ≥ ord(R)`.
In particular the minimal `r` for which the history presheaf is a sheaf on the `r`-block cover is exactly the gluing order `ord(R)`.
*Proof.* A section `s_A∈F(U_A)` is a partial assignment on `A` that is the restriction of some `x∈R`, i.e. an element of `π_A(R)`. Given a compatible family, for each `i` choose any `A∋i` and set `x_i:=s_A(i)`; if `A,B∋i` then `i∈A∩B` and overlap compatibility gives the same value, so `x` is well-defined. Compatibility on overlaps says exactly that the local assignments agree, so `x|_A=s_A∈π_A(R)` for every `|A|=r`; conversely every `x∈J_r(R)` yields a compatible family. Since `𝓤_r` covers `E`, an amalgamation `h∈K(R)` satisfies `h∩U_A=s_A` for all `A`; every event `e_{i,x_i}` lies in some `U_A`, and no other event can lie in every `s_A`, so `h=h_x` (a total assignment). Thus `h_x∈K(R)` iff `x∈R`. ∎

For `r=k`, `𝓤_k={E}` and `L_k=0`, so the presheaf is always a sheaf trivially; `r=1` tests the box property (`ord=1`, `L_1=0`), and parity `E_3` has `L_1=L_2=4`, `ord=3` — its presheaf fails to be a sheaf precisely on the 1- and 2-coordinate covers, matching Example C. For `E_5={(1,1),(1,2),(2,1)}`, `L_1=1`, `ord=2`, `β=2`: the single ungluable 1-block family is the corner choice `(2,2)∉E_5`. Thus T7's Lemma 1 support-overlap identity and T9's join defect are the **history-presheaf gluing defect** in the literal presentation.

---

## 4. Conflict order, prime multiplicity, and cohomology

**4.1 Conflict order `ρ`.** For finite hereditary `C`, let `N(C)` be its minimal non-faces and `ρ(C)=max{|F|:F∈N(C)}` (T3 Prop. 3 [D]). If a compatible family over a cover of `E` is ungluable, its union `X=⋃_i s_i ∉ C` contains a minimal non-face `F∈N(C)`, so `|F|≤ρ(C)`. Conversely `X` itself may be smaller than `ρ`. In the literal family `K(R)`:

**Proposition 4.1.** [D] If `L_r(R)>0`, then `r+1≤ρ(K(R))`: a minimal non-face `F⊆h_x` of an ungluable `x∈J_r(R)\setminus R` cannot have `|F|≤r` (every `r`-subset of `x` is realized, and `K(R)` is hereditary, so every subset of a realized partial assignment is a configuration). In particular `L_2(R)>0 ⇒ ρ≥3`; if `ρ=2` (binary conflict) then `L_r(R)=0` for all `r≥2` and `ord(R)≤2`. Also `ρ` does not bound the number of cover contexts: a conflicting pair can straddle two local sections and escape overlap checks (Example B's sections come from a family with a unique maximal `M`; the obstruction is the unavailable global union, not a conflict in `M`).
*Proof.* If `F` were a non-face of size `≤r`, it is contained in some `A` of size `r`; `x|_A∈π_A(R)` is realized by some `y∈R`, so `F⊆h_y∈K(R)`, and heredity gives `F∈K(R)`, contradiction. For `ρ=2`, every non-face contains a pair; since `J_2(R)` realizes every pair, no non-face exists, so `J_2(R)=R`. ∎

Thus conflict order is a **support-arity** invariant of a single forbidden set, while non-gluing is a **cover-and-section** obstruction; `ρ` bounds the size of the minimal failure set but does not decide which compatible families fail to glue.

**4.2 Prime multiplicity is convergent branching, not divergent branching.** For a stable event structure and event `e`, `p(e)=|{[e]_x:x∈C, e∈x}|`, where `[e]_x=∩{y∈C:y⊆x,e∈y}` (T3 §3; Winskel 1987 Prop. 1.2.6). In Example A, `p(a)=p(b)=p(c)=p(d)=1` (the least past of `a` is `{a}`, of `c` is `{a,c}`), yet `Max_C(∅)={{a,c},{b,d}}` has two elements: **divergent branching is invisible to `p`**. Conversely, Winskel's stable disjunctive-cause structure (`{0}⊢2`, `{1}⊢2`, `0#1`) has `p(2)=2` with each configuration having a unique branch-local past [P→: Winskel 1987 Ex. 1.2.2/1.2.7, pp. 331–333, as verified in T3] — **convergent role branching** at an event, not a multiplicity of maximal runs. The two branching notions are independent: `p` counts distinct minimal causal pasts of an event; `|Max_C(h)|` counts maximal continuations of a history.

**4.3 Sheaf cohomology: sound only after abelian linearization.** The set-valued gluing defect of Theorem 3 is an existence failure, not a group: `J_r\setminus R` need not be a coset, and `F_{K(R)}` need not be a sheaf. Standard cohomology applies after choosing a short exact sequence of abelian sheaves `0→F'→F→G→0`: a global section `s∈G(X)` lifts to `F(X)` iff its connecting class `δ(s)∈H^1(X,F')` vanishes, realized on a cover by the Čech 1-cocycle `t_{ij}=s_j-s_i` of differences of local lifts (p. 21; 1-cocycles/coboundaries pp. 16–17; long exact sequence p. 18) [P: E. Schmid, *Introduction to Sheaf Theory and Sheaf Cohomology*, notes, URL below]. For parity `E_3`, linearizing values in `𝔽_2` turns the odd-parity defect into a nonzero `H^1` class, a finite cochain certificate. But **nonvanishing is not necessary** in general: Abramsky–Mansfield–Barbosa's Čech class is sufficient but not complete (Hardy false positive; Prop. 4.1–4.3, §8) [P→: T9/T3], and T7 Prop. 3 shows component-cover `H^1` is identically zero for the marginal support presheaf of a join defect. The present history presheaf is separated but set-valued; no canonical abelian coefficient system is supplied by the fabric data.

---

## 5. Generativity, finite-witness boundary, and what is not claimed

**One-step generativity.** With `G⊆C` declared, `GenObs_G(h)` is an exact finite obstruction to a single new event/distinction after `h`. Two warnings:
1. **Not sustained generativity.** A preprogrammed finite tower or a computable constructor can satisfy `∀n ∃` one-step generative continuations while failing any observer- or encoding-relative open-ended predicate; Wave-2 T1/W7 and Wave-3 T1's `CG`/`UA`/`GA` remain the relevant level, and `GenObs_G` is only their one-step base case. Iterating does not escape this: in a finite `C`, an infinite `G`-chain is impossible; in an infinite finitely branching `C`, `∀h∈G ∃k∈G (h⊂k)` gives an infinite chain by König's lemma, but no single history contains the whole chain (cofinality is extra). 
2. **Finite-witness boundary (T4).** On finite `E` every obstruction here has the finite witness `(C,T,𝓤,(s_i))` (or the absence list). For infinite `E`, T4 Theorem 2 gives finite witnesses for closed finitary Boolean `C` (`EXT`/`ALL` and maximal extensions), while T4 Counterexamples 3.1–3.6 show failures for non-compact local state, non-closed `C`, and cofinal constraints (`FIN`), e.g. `C=P_fin(ℕ)` where every finite `S` is live but no maximal or cofinal history exists. The predicates of §1 remain definitions, but "no finite certificate" is possible there; this note does not extend the compactness theorems.

**Repair vs generativity.** Repair (Definition 1.3) is a continuation problem in `C_{-D}`; it reduces to deadlock/sterility in the amputated fabric (Example D). It is logically independent of generativity: a durable redundant fabric can be repairable without generating new distinctions, and an infinite preprogrammed tower can be generative in the one-step sense while fragile (T6 Prop. 5 [P→], R4). No single obstruction predicate measures both.

**Residual risks.**
- `F_C` is built from literal configurations (tokens); the identification of `J_r\setminus R` with ungluable families depends on the literal presentation and the all-`r`-block cover, as stated in Theorem 3. Non-literal presentations (quotient/observational equivalence, coarse-graining) are not covered.
- `C` may be non-hereditary (Examples A, B, D); the warning that single-event tests do not detect maximality matters. For infinite `C` the "finite list" certificate is unavailable.
- `ρ(K(R))` is defined for hereditary `C`; applying it to non-hereditary configuration structures requires the hereditary closure, which can change `ρ`.
- No novelty is claimed for event structures, reachable/maximal configurations, presheaf sheaf-theory, Čech cohomology, join/MVD obstructions, or the parity examples. The candidate packaging is the dynamic predicate suite (§1), Theorem 3's identity `L_r ↔` ungluable family count, and the amputated-fabric reduction of repair.

---

## 6. Evidence ledger (this pass)

**Primary sources read in this pass.**
- **[P]** R. van Glabbeek, G. Plotkin, *Configuration structures, event structures and Petri nets*, TCS 410(41):4111–4159 (2009), arXiv:0912.4023. Read/fetched from https://arxiv.org/pdf/0912.4023: Def. 1.1 p. 2 (configuration structure), Def. 1.3 p. 3 (enabling), Def. 1.5 p. 4 (pure), Thm. 2 p. 4 (every set system yields a pure event structure with `L(E(C))=C`), Def. 3.1 p. 13 (reachable), Def. 3.5 p. 16. No definition of "maximal configuration" found in extract; maximality is defined explicitly in §1 here.
- **[P]** S. Gogioso, N. Pinzani, *The Topology of Causality*, arXiv:2303.07148 (2023), https://arxiv.org/html/2303.07148: Def. 2.15–2.17 (presheaf, compatible family, separated/sheaf), Def. 2.22 (presheaf of causal functions), Thm. 2.30 (separated presheaf), Lem. 2.32 and Prop. 2.33 (solipsistic contextuality characterization), `Θ_3` not-a-sheaf example. Used as primary precedent that a history-function presheaf is separated but not a sheaf, and that failure is a set-valued non-gluing.
- **[P]** E. Schmid, *Introduction to Sheaf Theory and Sheaf Cohomology* (lecture notes), https://ericschmid-uchicago.github.io/notes/sheaf_final-15.pdf: §6.2 pp. 16–17 (Čech 1-cocycles/coboundaries and obstruction to realizing overlap data), p. 18 (long exact sequence), §6.5 p. 21 (connecting homomorphism `δ(s)∈H¹` measures obstruction to lifting a global section; unnumbered). Used only for the standard exact lifting statement, not for completeness claims.

**Prior-lane evidence reused (not re-fetched).**
- T3 §§1–3 (`ρ`, `p(e)`, Winskel Ex. 1.2.2/1.2.7, Rensink, parity triangle), T3 §7 open problem 1 (dynamic obstruction).
- T4 Theorems 1–3, Cor. 1.1–1.2, counterexamples 3.1–3.6 and 3.9; finite-witness boundary.
- T7 Lemma 1/2 (support-overlap and losslessness), Prop. 3 (component-cover `H¹=0`), §3.2 dictionary.
- T9 §1.1 (`J_r,L_r,ord,β`), (E1) parity, (E2) `E_5`, §2 obstruction taxonomy.
- Winskel 1987 Ex. 1.2.2/1.2.7 and Prop. 1.2.6 (via T3); Abramsky–Mansfield–Barbosa Props. 4.1–4.3, §8 (via T9/T3); Fagin MVD/join (via T9).

**Local validation (read-only Python, no files changed).** Enumerated: Example A `Max={ac,bd}` and `Live_{T_A}={∅,{a},{ac}}`; Example B unique maximal `M`, all four sections in `F_C(U_i)`, pairwise overlap-compatible, zero amalgamations, union `{a,b,c}∉C_B`; Example D amputated family `{∅,{x'},{y},{y'},{x'y'}}`, maximal `{y}` and `{x'y'}`, zero repairs; parity `E_3`: `|J_1|=|J_2|=8`, `L_1=L_2=4`, `J_3=R` (`L_3=0`), `ord=3`, matching Theorem 3.

**No other files were edited; no commit was made.**
