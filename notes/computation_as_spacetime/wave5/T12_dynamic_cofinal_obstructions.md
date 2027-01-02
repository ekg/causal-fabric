# T12 (Wave 5) — Dynamic Obstruction beyond Finite Fabrics: Infinite/Cofinal Histories, Partial Damage, Repair and Accumulation

*Wave-5 theory angle T12: extension of Wave-4 T5. Timeboxed synthesis (18 min). Labels: `[P]` primary source fetched/read in this pass, `[P→]` prior lane's verified primary source cited as such, `[D]` derived/proved here, `[O]` open/interpretive.*

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what a causal fabric must possess for coherent, *extended, generative* computation, and requires separating observable behaviour, causal realization and representation. Wave-4 T5 made continuation, branching, deadlock, non-gluing and repair exact predicates on a **finite** literal history presheaf, and flagged the infinite/cofinal boundary (T5 §5; Wave-3 T4) as untested. This note asks: which of those dynamic obstruction predicates acquire finite witnesses on infinite fabrics, which are irreducibly cofinal, and exactly how do continuation, deadlock, partial damage, repair and sustained accumulation separate?
2. **Alternatives / assumptions.** (i) A complete possibility fabric `(E,C)` on an arbitrary event set `E` (possibly infinite/uncountable) with no global clock, foliation, metric, dimension or supplied topology; (ii) `C⊆2^E` arbitrary, not necessarily hereditary, rooted or conflict-free; a task class `T⊆C`; (iii) the literal history presheaf `F_C(U)={h∩U:h∈C}` on `(2^E,⊆)`; (iv) damage `D⊆E` (possibly infinite) with survivor `s=h\D` and amputated family `C_{-D}`; (v) product topology on `2^E` (finite-coordinate observations) and the named compact/closed classes below. Infinite set-theoretic caveat: compactness of `2^E` for arbitrary `E` is Tychonoff/BPI; for finitary finite-domain constraints this is exactly Cowen's CCT (equivalent over ZF to BPI) [P: Cowen 1998, Thms 3.1 p. 99, 3.4–3.5 pp. 100–101]; countable `E` uses ordinary compactness of Cantor space.
3. **Advance / boundary / failure.** Advance: exact infinite/cofinal definitions; a finite-witness theorem for *negative existential* dynamic obstructions on closed `T`/`C` (sterility, repair obstruction under arbitrary partial damage, failure of a cofinal `T`-history, failure of gluing) with short compactness proofs; a separation between finitely refutable viability obstructions and non-finitely-witnessed maximality/branching/accumulation; an exact escape ledger (non-closed `C`/`T`, cofinal `FIN`, infinite local state, non-compact maximal-configuration space). Boundary: positivity of continuation, maximality, branching and sustained accumulation are not finitely certified; `GA`/`NGA` have no finite certificate either way [P→: Wave-4 T1]. Failure would be to report "compactness" as a generativity theorem or to treat finite subfamily gluing as existence of a finite global history.
4. **Proxy avoidance.** No scalar obstruction count or "coherence number" is proposed. The load-bearing content is the exact finite/cofinal predicate split, the compactness quantifier structure, and the counterexamples each violating one named hypothesis.
5. **Unresolved / redirection.** Open-ended generativity (`CG`/`UA`/`GA`/`NGA`) is not captured by any obstruction predicate here. Operator-valued/indefinite-order analogues are outside this Boolean note. No geometry/physical lift is claimed.

---

## 1. Infinite/cofinal history presheaf and exact dynamic predicates

Let `E` be any set of events (tokens; no intrinsic labels) and let `C ⊆ 2^E` be a **history family** (the complete set of admissible histories; histories may be infinite). `C` need not be hereditary, finite-complete, conflict-free, or closed. Write `2^E` with the product topology (basic opens are finite-coordinate cylinders). Order `C` by `h ⊑ k ⇔ h ⊆ k`.

**Definition 1.1 (history presheaf).** For `U ⊆ E`, let
`F_C(U) := { h∩U : h∈C }`, with restrictions `res_{U,V}:F_C(U)→F_C(V)`, `s↦s∩V` for `V⊆U`.
Then `F_C` is a separated presheaf: `Γ(F_C)=F_C(E)=C`; if two global sections agree on a cover they are equal. On a cover `𝓤={U_i}` of `E`, a compatible family `(s_i∈F_C(U_i))` is **gluable** iff `∃h∈C ∀i (h∩U_i=s_i)`; since `𝓤` covers `E`, any amalgamation equals `h_𝓤:=⋃_i s_i`, so
`(s_i) glues ⇔ h_𝓤 ∈ C`.
`F_C` is a sheaf on `𝓤` iff every compatible family glues. This extends Wave-4 T5 Fact 2 to arbitrary `E`; separatedness is the general form of the Gogioso–Pinzani separated-presheaf phenomenon [P→: T5, arXiv:2303.07148 Thm 2.30].

**Definition 1.2 (continuation, deadlock, branching, sterility).** Fix `T⊆C` (task/viability class; histories realizing the required function, record, closure or construction target). For `s⊆E` (possibly infinite, possibly not a configuration) and `h∈C`:
- **Live_T(s)**: `∃k∈T (s⊆k)`.
- **Absolute deadlock**: `Dead_C(h)`: `∀k∈C (h⊆k ⇒ k=h)` (inclusion-maximal in `C`).
- **Sterile deadlock**: `Sterile_T(h)`: `¬Live_T(h)`.
- **Branching**: `B_C(h)`: `|Max_C(h)| ≥ 2`, where `Max_C(h)={k∈C:h⊆k, k maximal in C}`. Note: for infinite `C`, `Max_C(h)` may be infinite and its elements may be infinite.
- **Finite-incompatibility branching**: `B^{fin}_C(h)`: `∃` finite `h_1,h_2∈C` extending `h` with no common upper bound in `C`. For closed `C`, `B^{fin}_C(h) ⇒ B_C(h)` (Zorn/compactness), but not conversely (§3, E6).
- **Ungluable family**: a compatible family on a cover `𝓤` with no amalgamation in `C`.

**Definition 1.3 (cofinal histories, cofinal families, accumulation).**
- **Cofinal `T`-history**: `CofHist_T` : `E∈T` (one admissible task history contains every event of the fabric).
- **Directed cofinal `T`-family**: a family `{h_i∈T}_{i∈I}` covering `E` (every `e∈E` lies in some `h_i`). If `E∈T`, the constant family `{E}` is one. If `T` is directed (any two `T`-histories have a common `T`-extension), a directed cofinal family can be organized into a cofinal chain.
- **Progressive cofinal `T`-chain**: a strictly increasing sequence `h_0⊂h_1⊂...` in `T` with `⋃_n h_n=E` (or cofinal in `E` with respect to a declared order). This is the dynamic-obstruction shadow of Wave-3 T1 `UA`; it records unbounded strict continuation, **not** operational-type innovation.
- **Cofinal section family on an exhaustion**: for the directed cover `𝓕={F⊆E : F finite}` of `E`, a compatible family `(s_F∈F_C(F))_{F∈𝓕}` with `⋃_F s_F=E`; it glues iff `E∈C`. This is the presheaf form of a cofinal history.

**Definition 1.4 (partial damage and repair).** Let `h∈C`, `D⊆E` be the (possibly infinite) destroyed set, survivor `s:=h\D`, available post-damage events `E\D`, amputated family `C_{-D}:={c∈C:c∩D=∅}`. A **repair** is `k∈T∩C_{-D}` with `s⊆k` (equivalently `s⊆k⊆E\D`). The **repair obstruction** is
`RepObs(h,D,T):⇔ ¬∃k∈T (s⊆k⊆E\D)`.
This extends T5 D1.3 to infinite/partial damage; note `s` can be infinite and `D` can be finite, infinite, or cofinite. If `D=∅`, `RepObs` is sterility `¬Live_T(h)`.

**Definition 1.5 (one-step and cofinal generative continuation).** With declared `G⊆C`, `GenObs_G(h):⇔ ¬∃k∈G (h⊂k)`. Define `CofAcc_G`: existence of a strictly increasing cofinal `G`-chain (Def. 1.3). Both are structural predicates; neither is a definition of open-ended/algorithmic generativity (`CG/UA/GA/NGA`, §4).

---

## 2. Finite-witness criteria on closed classes

Give `2^E` the product topology; `C` is **closed** iff it is the solution set of a family of finitary Boolean constraints on finite sets of events (clopen cylinder conditions), equivalently closed under pointwise limits of nets. Let **K_closed** be the class of data `(E,C,T)` with `E` arbitrary, `C,T⊆2^E` closed, `T⊆C`, and sections in `F_C`.

### Theorem 1 (finite witnesses for negative-existential dynamic obstructions on `K_closed`). [D]

Let `(E,C,T)` be in `K_closed` (with `T` closed in `2^E`). Then:

**(a) Sterility / no continuation is finitely witnessed, even for infinite `s`.** If `¬Live_T(s)` (`s⊆E` arbitrary, possibly infinite), there is a finite `F⊆s` such that `¬Live_T(F)`; equivalently no `T`-history contains `F`. In particular, for infinite `h∈C`, the absence of a continuation in `T` has a finite event witness.

**(b) Repair obstruction under arbitrary partial damage is finitely witnessed.** If `RepObs(h,D,T)` for arbitrary `h∈C` and arbitrary `D⊆E` (possibly infinite), there exist finite `F⊆s=h\D` and finite `D_0⊆D` such that there is no `k∈T` with `F⊆k` and `k∩D_0=∅`. Hence the obstruction depends on only finite survivor and finite damage data.

**(c) Failure of a cofinal `T`-history is finitely witnessed.** `CofHist_T` (i.e. `E∈T`) holds iff every finite `F⊆E` lies in some `k∈T`. Consequently, if `E∉T`, there is a finite `F⊆E` with no `T`-extension.

**(d) Non-gluing on an arbitrary cover is finitely witnessed.** Let `𝓤={U_i}_{i∈I}` be any cover of `E` (arbitrary cardinality) and `(s_i∈F_C(U_i))` a compatible family. If `(s_i)` is ungluable, there is a finite subfamily `J⊆I` such that no `c∈C` satisfies `c∩U_i=s_i` for all `i∈J`. In particular, if every finite subfamily glues then the whole family glues.

*Proof.* (a) For `e∈s`, set `K_e:={k∈T:e∈k}`, closed in `2^E`. For any finite `F⊆s`, `K_F:=⋂_{e∈F}K_e`. By assumption `⋂_{e∈s}K_e=∅`. Since `T` is closed in the compact space `2^E` (Tychonoff; countable case Cantor compactness), it is compact, and the closed sets `K_e⊆T` have empty intersection. The finite-intersection property fails: some finite `F⊆s` has `K_F=∅`, i.e. `¬Live_T(F)`. Note `T` closed is used; `C` closed is not needed here.
(b) Let `K:= {k∈T : s⊆k and k∩D=∅} = ⋂_{e∈s}{k∈T:e∈k} ∩ ⋂_{d∈D}{k∈T:d∉k}`. Each set in the intersection is closed in `T`; `K=∅` and `T` compact, so some finite subintersection is empty: finite `F⊆s`, `D_0⊆D` with `{k∈T:F⊆k, k∩D_0=∅}=∅`.
(c) If every finite `F⊆E` has some `k_F∈T` containing `F`, the closed sets `K_F={k∈T:F⊆k}` have the finite-intersection property (finite intersections are `K_{∪F_j}`), hence `⋂_{F finite}K_F≠∅`. But that intersection is `{k∈T:E⊆k}={E}` (as `E` is the whole event set), so `E∈T`. Contrapositive gives the finite witness.
(d) Let `h:=⋃_i s_i`. Because `𝓤` covers `E`, if `h∈C` then `h∩U_i=s_i` for every `i` (compatibility ensures no section adds an event inside another cover member), so the family glues. Hence ungluable implies `h∉C`. Since `C` is closed in `2^E`, there is a basic clopen cylinder `N` containing `h` with `N∩C=∅`; `N` fixes the characteristic function on some finite set `F⊆E`. For each `e∈F` choose `i(e)` with `e∈U_{i(e)}` and put `J:={i(e):e∈F}`, finite. If `c∈C` matched `c∩U_i=s_i` for all `i∈J`, then for every `e∈F` (covered by some `U_{i(e)}∈J`), `e∈c` iff `e∈s_{i(e)}` iff `e∈h`; thus `c|_F=h|_F`, so `c∈N`, contradiction. Therefore the finite subfamily `J` is ungluable. `∎`

**Remarks.**
1. Theorem 1 is a finite-witness theorem only for **negative existential** statements (no continuation, no repair, no cofinal history, no amalgamation). It does not say that a live continuation, repair or cofinal history is finite or finitely certifiable.
2. (d) requires only **closed `C`**, not heredity, finitarity of `C` as clauses, or finite `E`. It also shows the Wave-4 Example B obstruction has a smaller finite witness than its full cover: sections on `U_1={a,b}, U_2={a,c}, U_4={d}` are already ungluable (Python check: minimal ungluable subfamilies of sizes 3 and 4; §7).
3. **Corollary 1.1 (finite-damage compactness, fixed survivor).** If `T` is closed and for every finite `D_0⊆D` there exists `k∈T` with `s⊆k` and `k∩D_0=∅` (fixed survivor `s`), then there exists `k∈T` with `s⊆k⊆E\D`. This is the contrapositive of (b). The hypothesis "fixed survivor" is essential to the compactness argument; when growing damage also shrinks the survivor (`s_D=h\D`), the requisites are not nested, and compactness does not apply in this form (see §4 and open problem O2).
4. **`Dead_C(h)` and maximality are not finite-existential.** Existence of maximal extensions for closed `C` is *not* guaranteed by finitary satisfiability alone in the non-closed case; for closed `C` it does follow by Zorn, since a chain of configurations has its union in `C` by closedness. But "`h` is maximal" is a universal statement over all events and is not finitely witnessed even for closed `C`: E5 in §3 is a closed finitarily definable family with a maximal configuration whose maximality requires infinitely many clauses.
5. **Compactness of the space of maximal configurations is a strictly stronger named hypothesis.** Past-finite event structures (`↓e` finite) have bifinite (Lawson-compact) configuration domains [P: Abbes–Keimel 2006, §2.5 pp. 12–13; Thm 1 p. 13]; their space `M_D` of maximal configurations is a projective limit of finite sets iff it is compact [P: ibid., Thm 3 p. 20]. Compactness of `M_D` is sufficient for finite projections of maximal histories but does not make branching or maximality finitely witnessed; Examples 1–2 of `[P: ibid., pp. 20–21]` show non-compact `M_D` even with infinitely many immediate successors (Ex. 1) and with bounded immediate branching ≤3 (Ex. 2). A sufficient condition is that every event belongs to a finite *intrinsic* downward-closed subset [P: ibid., Ex. 3 p. 21].

---

## 3. Exact escape ledger: where finite witnesses fail

All examples are classical-definite Boolean fabrics unless stated. Each violates exactly the named hypothesis of Theorem 1 or asks for a positive/universal predicate.

| # | Object | Hypothesis violated | Finite data | Global truth | Source |
|---|---|---|---|---|---|
| E1 | `(N,<)` labels `q_n∈N`, `q_{n+1}=q_n−1` | compact local state | every finite interval satisfiable | no global `N`-valued section | `[P→]` T7 CE7 / T4 3.1 |
| E2 | `C=P_fin(N)`, cover `U_n={n}`, sections `s_n={n}` | closedness of `C` | every finite subfamily glues to a finite set `∈C` | whole family ungluable: `N∉C` | `[D]` |
| E3 | `x_n=1 ∀n` plus cofinal `FIN` ("finitely many 1s") | finitary constraint/closedness | every finite subset satisfiable | unsatisfiable | `[P→]` T7 CE8 / T4 3.4 |
| E4 | `C=2^N` closed, `T={finite sets of size 2}` non-closed, `s={0}`, `D=N\{0}` | closedness of `T` | every finite `D_0⊆D` has repair `{0,m}`, `m∉D_0` | `RepObs`: only candidate `{0}∉T` | `[D]` |
| E5 | `C={∅}∪{{n}:n∈N}` closed (pairwise-exclusivity clauses) | maximality has no finite certificate | any finite subset of clauses allows `{0,e}` with fresh `e` | `{0}` is maximal; no `ALL`; maximality needs all pairwise clauses | `[D]` |
| E6 | `C={∅,Evens,Odds}` closed finitarily definable by pairwise clauses | branching not finite-existential | only finite config is `∅`; no two finite incompatible extensions | `Max_C(∅)={Evens,Odds}` infinite; `B_C(∅)` true, `B^{fin}_C(∅)` false | `[D]` |
| E7 | `T={∅,E}` on infinite `E`, closed (all-equal clauses) | progressive cofinal chain needs more than `E∈T` | every finite `F` has extension `E`; `∅⊂E` one strict step | `CofHist_T` true, but no strict cofinal chain of length >1 in `T` | `[D]` |
| E8 | `C=P_fin(N)`, `T=C`, chain `[n]={0,...,n−1}` | closedness of `C` | every `[n]∈C`, strict cofinal chain | `⋃[n]=N∉C`; no cofinal `C`-history; no maximal config | `[D]` |
| E9 | Abbes–Keimel Ex. 1 tree (infinitely many successors); Ex. 2 bounded branching ≤3 | compactness of maximal-config space | finitely branching in Ex. 2 | `M_D` noncompact; limit `0` nonmaximal | `[P]` Abbes–Keimel pp. 20–21 |

**Why E2/E4/E6/E8 matter.**
- E2 is the exact infinite non-gluing escape: all finite subfamilies glue, yet the cofinal union is outside `C`. This is the cofinal failure behind the `T3/T9` "join defect at infinity"; closedness is the exact dividing line.
- E4 shows that **infinite partial damage can defeat finite-damage reasoning** when the task class is not closed; with closed `T`, Theorem 1(b) shows infinite damage adds no new obstruction beyond a finite `D_0`.
- E6 shows that for infinite histories, branching can be real while every finite configuration is trivial; the finite case (T5 Example A) has finite maximal histories, so this phenomenon is genuinely infinite.
- E8 shows that cofinal accumulation can occur with **no global cofinal history** if `C` is not closed. This is the sharp boundary between `UA`-like accumulation (a chain of admissible finite histories) and `E∈C` (one history containing the whole fabric).

**Named compact/closed classes summary.** (i) `E` finite: all T5 predicates decidable; no infinite escapes. (ii) `C,T` closed in `2^E`: Theorem 1 applies; failure of gluing/sterility/repair/cofinal history is finitely witnessed; maximality/branching/positive accumulation are not. (iii) Past-finite event structures: bifinite configuration domain; maximal-configuration space compact under finite intrinsic downsets (Abbes–Keimel Ex. 3), noncompact otherwise (Ex. 1–2). (iv) Non-closed/cofinal classes E1–E9: finite-witness fails.

---

## 4. Continuation, deadlock, repair and open-ended generativity

### 4.1 Predicate ledger (infinite/cofinal extension of T5 §2)

| Predicate | Meaning on infinite fabric | Finite witness on `K_closed`? | Escape |
|---|---|---|---|
| `¬Live_T(s)` (sterility/no continuation) | no `T`-history extends `s` | **yes**, finite `F⊆s` (Thm 1a) | — for closed `T` |
| `Live_T(s)` (positive continuation) | some `T`-history extends `s` | no positive finite certificate in general; may require infinite `k` | E6/E7: `T` contains only infinite configs |
| `Dead_C(h)` (absolute deadlock) | `h` inclusion-maximal in `C` | no finite certificate; existence for closed `C` by Zorn | E5 |
| `Sterile_T(h)` (sterile deadlock) | `¬Live_T(h)` | **yes** (Thm 1a) | E1 (noncompact); E3 (nonclosed) |
| `B_C(h)` (branching ≥2 max extensions) | `|Max_C(h)|≥2` | no; finite-incompatibility `B^{fin}` is sufficient when `C` closed but not necessary | E6, E9 |
| Ungluable compatible family on cover | no amalgamation in `C` | **yes**, finite subfamily (Thm 1d) for closed `C` | E2, E3 |
| `RepObs(h,D,T)` | no `T`-repair avoiding `D` | **yes**, finite `F⊆s`, finite `D_0⊆D` (Thm 1b) | E4 (nonclosed `T`), E1 |
| `CofHist_T` failure (`E∉T`) | no cofinal `T`-history | **yes**, finite `F⊆E` with no `T`-extension (Thm 1c) | E2/E3/E8 (nonclosed) |
| Progressive cofinal `T`-chain | strict `h_n∈T`, `⋃h_n=E` | no; `E∈T` not sufficient | E7, E8 |
| `CofAcc_G` (cofinal `G`-accumulation) | unbounded strict continuation | no positive finite certificate | E7/E8; preprogrammed W5/W7 |

### 4.2 Continuation and deadlock.
The infinite extension preserves the finite separation: branching, deadlock and non-gluing remain independent (T5 Examples A–D embed in `K_closed` by taking finite `E`). New at infinity is a **quantifier asymmetry**: "no continuation" is `Π_1` over histories and finitely refutable on compact `T`; "there is a continuation" is `Σ_1` and may require an infinite history with no finite certificate; "no cofinal history" is finitely refutable, but "there is a cofinal history" is not equivalent to any finite-stage certificate (Thm 1c gives only the refutation direction). Zorn/compactness gives maximal extensions for closed `C`, but a maximal extension is not a deadlock unless it also fails `T`, and maximality itself is not finitely witnessed (E5); the Abbes–Keimel compactness of `M_D` is the named topological condition under which maximal histories admit a projective finite-stage presentation [P: Thm 3], not a finitary characterization of a given maximal history.

### 4.3 Partial damage and repair.
For closed `T`, **even infinite partial damage has a finite obstruction certificate**: Theorem 1(b) says some finite surviving core `F` and finite destroyed set `D_0` already block every `T`-repair. Equivalently, by Corollary 1.1, a fixed survivor is repairable against every finite subdamage iff it is repairable against the whole damage. Repair remains exactly a continuation/deadlock problem in the amputated fabric `C_{-D}`, now on infinite sets: `RepObs(h,D,T) ⇔ ¬Live_{T∩C_{-D}}(s)`. The escape E4 shows this compactness uses closedness of `T`; with `T={finite 2-sets}` and infinite `D=N\{0}`, every finite damage is repairable by `{0,m}`, while no repair exists globally. Repair is logically independent of generativity (as in T5/Wave-3 R4/T7): a static redundant fabric can be repairable with no new distinctions; an oracle tower can be generative but fragile.

### 4.4 Sustained accumulation and open-ended generativity.
- **One-step `GenObs_G`** is the only generative predicate with a direct finite obstruction form; it is not sustained generativity (T5 §5).
- **Cofinal accumulation `CofAcc_G`** is a positive cofinal predicate. For closed `C,T`, a cofinal chain in `T` forces `E∈C` (the limit of the chain lies in closed `C`), but `E∈T` does not imply a strict cofinal chain (E7). Conversely, non-closed `C=P_fin(N)` has a strict cofinal chain `[n]` whose union `N` is outside `C` (E8). Thus compactness converts cofinal *refutation* into finite witnesses but cannot certify unbounded positive accumulation; E7 shows even `E∈T` is not enough.
- **`CG`/`UA`/`GA`/`NGA`.** `CofAcc` is at most the structural skeleton of Wave-3 T1 `UA`; it does not require the construction relation `A_i⇒A_{i+1}`, distinct operational types, or positive algorithmic innovation. Wave-4 T1's density no-go shows `GA` and `NGA` have no finite positive or negative certificate: every finite trace cylinder contains both computable (preprogrammed) and noncomputable traces [P→: Wave-4 T1 Thm 1/Prop. 2.5]. Therefore **no finite-witness compactness theorem can turn an obstruction theory into a sustained-generativity criterion**: the compactness theorems of §2 concern *viability* (continuation, repair, cofinal admissibility) and are silent on whether an admitted cofinal history accumulates genuine innovation. A preprogrammed tower (W5/W7) passes `CofHist`/`CofAcc` on a closed finitary `T` while having `GA`/`NGA` false; an incompressible oracle tower (W8) can satisfy both reflectance and innovation but adds an external noncomputable stream [P→: Wave-3 T1 Thm 3, Wave-4 T1]. This is a sharp boundary, not a defect of the present formulation.

---

## 5. What is not claimed; open problems

- **Not claimed:** any novelty for compactness, Tychonoff/BPI, Cowen CCT, Zorn, bifinite domains, or Abbes–Keimel's maximal-configuration compactness. The packaging is the infinite/cofinal dynamic predicate suite (§1), Theorems 1(a)–(d), the finite/cofinal split of §4, and the escape ledger §3. No geometry, dimension, quantum, or physical claim is made.
- **No finite positive certificate for `Live_T`, `B_C`, `CofHist_T`, `CofAcc`, `GA`, `NGA`.** Theorem 1 only refutes failures.
- **Open.** (O1) Characterize finite-witness behavior for non-Boolean/infinite local state (e.g. compact Hausdorff fibres with closed finitary constraints; Wave-3 T4 Thm 1 gives FWP, but the gluing/repair versions for non-Boolean sections are not written here). (O2) Repair under *growing* damage `s_D=h\D` where the positive survivor constraints shrink with `D`: Corollary 1.1 does not apply; find an exact compact class or a closed-`T` counterexample. (O3) A conflict-robust/indefinite-order cofinal accumulation predicate with a finite-witness classification. (O4) Whether Abbes–Keimel finite intrinsic downsets give a useful sufficient class for cofinal `T`-chain existence (not just maximal-configuration compactness).

---

## 6. Evidence ledger (this pass)

**Primary sources fetched and read in this pass.**
- **[P] R. Cowen, "A compactness theorem for infinite constraint satisfaction," *Reports on Mathematical Logic* 32 (1998), 97–107.** Full PDF fetched from https://rml.tcs.uj.edu.pl/rml-32/cowen.pdf. Theorem 3.1 p. 99 (CCT: finite-subinstance satisfiability ⇒ global satisfiability for finitary constraints over finite domains); Theorems 3.4–3.5 pp. 100–101 (CCT ⇔ BPI over ZF); Theorem 3.6 p. 101 (2-valued binary restriction weaker than BPI). Used for the finite-witness boundary and set-theoretic qualification.
- **[P] S. Abbes, K. Keimel, "Projective topology on bifinite domains and applications," *Theoretical Computer Science* 365(3) (2006), 171–183; HAL hal-00350211v1.** Full PDF fetched from https://hal.science/hal-00350211v1/document. §2.5 pp. 12–13: configuration domain of an event structure with `↓e` finite is a bifinite domain; Theorem 1 p. 13: bifinite domains are Lawson compact with projective topology = Lawson topology; Theorem 3 p. 20: space `M_D` of maximal elements is a projective limit of finite sets iff it is compact; Examples 1–2 pp. 20–21: noncompact `M_D` for an infinitely-branching tree and for a bounded-branching (≤3) bifinite domain; Example 3 p. 21: every event in a finite intrinsic downward-closed subset implies `M_D` compact. Used for the named compact class of maximal histories and the failure of finite branching to ensure compactness.
- **[P] S. Abramsky, A. Jung, *Domain Theory* (corrected expanded version of Handbook of Logic in Computer Science vol. 3 chapter, 1994/2007).** PDF fetched from https://achimjungbham.github.io/pub/papers/handy1.pdf. Definition 2.2.1 p. 18 (way-below/compact element `x≪x`); Definition 2.2.6 p. 19 (continuous/algebraic domain, basis of compact elements); Proposition 2.2.7 p. 19 (`D` algebraic iff `x=⊔↑K(D)x`); §2.2.3–2.2.5 on inductive closure systems. Used as the standard domain-theoretic reference behind closed/compact finitary configuration classes; no venue page claim beyond the on-line pagination.

**Prior-lane evidence reused (not re-fetched).** Wave-4 T5 §§1–5 (finite history presheaf, predicates, Theorem 3, Example separation, finite-witness boundary), Wave-4 T4 §6 (infinite finite-witness open problems), Wave-3 T4 Theorems 1–3 and Counterexamples 3.1–3.9, Wave-2 T7 Theorems 4–8 and Counterexamples 7–8, Wave-3 T1 D1–D9 and Theorems 2–4 (`CG/UA/GA/OED`), Wave-4 T1 Theorems 1–4/Prop. 2.5 (`GA`/`NGA` density no-go), Wave-3 R4 (repair/replacement), Wave-4 T7/R7 (repair vs generativity).

**No novelty claim** is made for standard compactness/compact-Hausdorff facts, Tychonoff/BPI, Cowen CCT, Zorn's lemma, domain-theoretic compactness, or Abbes–Keimel's results.

---

## 7. Local validation (read-only Python; no files changed)

- **Example B finite subfamily witness (Theorem 1(d)).** `C_B={∅,{a,b},{a,c},{b,c},M}`, `M={a,b,c,d}`, cover `U_1={a,b},U_2={a,c},U_3={b,c},U_4={d}`, sections `{a,b},{a,c},{b,c},∅`. Pairwise compatibility true. Enumerated all subfamilies: no ungluable subfamily of size 1 or 2; ungluable size-3 subfamilies `{U_1,U_2,U_4}`, `{U_1,U_3,U_4}`, `{U_2,U_3,U_4}`; full size-4 also ungluable. Verifies the finite-subfamily witness and that minimal witness can be smaller than the cover.
- **E6 closed finitary definability check.** On `N_m` for `m=2..6`, enumerated all subsets satisfying the finitary clauses: all even coordinates equal, all odd coordinates equal, no even-odd pair both true. Solution sets: `m=2: {∅,{0},{1}}`; `m=3: {∅,{0,2},{1}}`; `m=4: {∅,{0,2},{1,3}}`; `m=5: {∅,{0,2,4},{1,3}}`; `m=6: {∅,{0,2,4},{1,3,5}}`. Union over finite `m` is exactly `{∅,Evens,Odds}`; every finite `m` has maximal extensions evens/odds on `N_m` (and for `m=2` they are finite singletons), illustrating E6's infinite branch phenomenon.
- **E4 repair escape.** `T={finite 2-element subsets}`, `s={0}`, `D=N\{0}`: no `k∈T` contains `{0}` and avoids `D`; for every finite `D_0⊆D` there is `m∉D_0` with `{0,m}∈T` avoiding `D_0`. Hand-checked.
- **E7/E8/E2.** `T={∅,E}` closed: `E∈T`, all finite `F` extendible, only strict steps `∅⊂E`; no strict infinite cofinal chain in `T`. `C=P_fin(N)`: chain `[n]` strict, union `N∉C`; singleton cover sections `{n}` all finite subfamilies glue, whole not. Hand-checked.

---

## 8. Manifest

- **Created:** `notes/computation_as_spacetime/wave5/T12_dynamic_cofinal_obstructions.md` (this file).
- **Modified:** no other files; no commit.
- **Validation:** read-only Python enumeration above; hand-checked proofs and counterexamples; primary sources Cowen 1998, Abbes–Keimel 2006, Abramsky–Jung fetched/read at the cited locators.
- **Residual risks:** (1) `K_closed` compactness uses Tychonoff/BPI for arbitrary `E`; exact choice strength for uncountable `E` is inherited from Cowen and not reproved. (2) `T` closed is needed for Theorem 1(a),(b),(c); `C` closed is needed for (d); the note states both explicitly, but mixed cases (closed `C`, non-closed `T`) only have the reported escapes, not a complete classification. (3) Abbes–Keimel journal/HAL pagination differs; locators are given as HAL preprint pages plus theorem numbers. (4) The cofinal-chain discussion uses `E` as the set of all events; for event structures with conflicts a configuration need not be a downset of `E` in the order-theoretic sense, and the note does not import causal-order cofinality beyond the literal subset union. (5) No claim is made for operator-valued/indefinite-order fabrics.
