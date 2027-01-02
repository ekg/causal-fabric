# R7 — Conflict-Fabric Fibrations and Covering Twins (Exact Lab)

*Wave-4 exact experiment note, Computation as Spacetime. Strict 22-minute
timebox. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`,
`WAVE4_BRIEF.md`, Wave-3 T6/R6 notes and code, and Wave-4 T7 before acting.
Only `experiments/computation_as_spacetime/wave4/R7_conflict_coverings/` and
this note were created; no other edits; no commit.*

**Evidence labels.** `[C]` exact finite computation committed in
`experiments/computation_as_spacetime/wave4/R7_conflict_coverings/results.json`
(19 independent checks, 15 unittest tests); `[D]` definition/derivation/
obstruction; `[P]` primary source fetched and read this pass; `[W3]/[W4]`
inherited result read here; `[OPEN]` unresolved. No physical, quantum-gravity,
dimensional or novelty claim.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** What does a causal fabric need for sustained
   generative organization, and specifically what are the exact conflict-fabric
   analogues of fibration/lifting, past views, and minimum base for
   rooted/non-hereditary acyclic branching/conflict structures? R7 supplies the
   committed exact lab for Wave-4 T7 and closes Wave-3 T6/R6 definitional gaps.
2. **Alternatives and assumptions.** (a) Carrier: prime conflict fabric
   `(E,<,#)` with hereditary symmetric conflict vs poset event structure
   `(E,Conf,λ)` with coherent prefix-closed family of labelled posets
   (non-hereditary configurations, disjunctive causes). (b) Conflict: stored
   oriented relation `R` vs symmetric `sym(R)`; symmetric heredity vs
   orientation closure vs derived non-co-occurrence conflict. (c) Fibration:
   order fibration + weak/strong conflict lifting vs anchored configuration
   fibration (ACF) weak/proper, labelled or label-forgetting. (d) Past view:
   rooted induced subfabric vs principal-history profile `H(x)`.
3. **Advance / boundary / failure.** Advance: exact oriented-vs-hereditary
   definition and resolution of the R6 caveat; proof that R6 cross-sheet
   covers are weak but not strong conflict fibrations (emergent intra-fibre
   conflict); corrected exact past-view canonical code (R6 order-bit bug);
   connected rooted conflict cover twin `P→B` verified as proper ACF; exact
   minimum-base tables and exhaustive unique minimum past-view base for R6
   covers; label-precision corrections to T7. Boundary: derived conflict is
   symmetric but not hereditary on `B,P`, so global hereditary conflict
   lifting is obstructed. Failure: treating R6 oriented storage as a heredity
   failure; treating the R6 covers as strong conflict fibrations; equating
   weak and proper minimum bases; importing D2 label clauses while reporting
   label-forgetting counts.
4. **Avoiding proxy progress.** Counts are evidence for exact exhaustiveness
   claims only. Load is carried by the definitions, the four exact
   separations/obstructions, and the verified finite twins.
5. **Unresolved / redirection.** No general minimum-base uniqueness theorem;
   no infinite/locally finite conflict covering theory; no observer
   architecture recovering the proper base; ACF remains stronger than
   Baldan–Raffaetà foldings. These remain open rather than new ladder targets.

---

## 1. Definitions made exact in this lab

**D1 (prime conflict fabric and hereditary conflict) `[P: Baldan–Raffaetà
Def. 6–7 p. 6]`.** `F=(E,<,#)`, `<` strict partial order, `#` symmetric,
irreflexive and hereditary: `x#y ∧ y<z ⇒ x#z` (and by symmetry the dual).
Configurations `Conf(F)` are the conflict-free downsets. The family contains
`∅`, is left-closed under causal past, and is **not hereditary** under
arbitrary subsets (diamond `{a,b}∈Conf` but `{b}∉Conf`).

**D2 (oriented conflict vs symmetric heredity) `[D]`.** For a stored oriented
relation `R`, the conflict is `#=sym(R)=R∪R^{-1}`.
- *Symmetric heredity* is D1's condition on `#`.
- *Orientation closure* is: for every `(a,b)∈R`, `b<c ⇒ (a,c)∈R` and
  `a<c ⇒ (c,b)∈R`. It implies symmetric heredity of `sym(R)`, does not force
  symmetry, and is strictly stronger than symmetric heredity alone.
Prior art: asymmetric event structures use an oriented conflict `↗` with
`x<y⇒x↗y`, `x↗y∧y<z⇒x↗z`, acyclicity and closure (Baldan–Raffaetà Def. 8
p. 7 `[P]`); flow event structures make conflict non-hereditary and allow
disjunctive causes (Def. 10 pp. 8–9 `[P]`). No novelty is claimed.

**D3 (poset event structure and past views) `[P: Def. 1–3 pp. 4–5]`.**
`S=(E,Conf(S),λ)`, `Conf(S)` coherent and prefix-closed family of finite
labelled posets, `E=⋃Conf(S)`. Past view of `x`: principal-history profile
`H_S(x)={C[x]:C∈Conf(S),x∈C}`, `C[x]={z∈C:z≤_C x}` with restricted local
order, compared up to root- and label-preserving poset isomorphism. For a
prime fabric, `v_F(e)=(↓e,<,#,e)` up to rooted order+conflict isomorphism.
Derived conflict `#_S` is: no configuration contains both events.

**D4 (conflict fibrations on prime fabrics) `[D]`.**
- *Order fibration*: surjective `p:F→B`, order monotone, unique lower and upper
  order lifts including reflexive base equality `b=p(x)` (so same-fibre causal
  relations are also excluded).
- *Weak conflict fibration*: order fibration + unique conflict lift (for every
  `x` and `b#p(x)`, unique `y` over `b` with `x#y`).
- *Strong conflict fibration*: weak + weak conflict monotonicity
  `x#y⇒p(x)#p(y)`, which forbids intra-fibre conflicts.

**D5 (anchored configuration fibration, ACF) `[W4: T7 D2]`, `[D]`.** On poset
event structures `p:S→T`:
1. strong configuration morphism (`λ_T∘p=λ_S`; injective on each `C`;
   `p(C)∈Conf(T)`);
2. order well-definedness (same image event set ⇒ same induced order);
3. base coverage (`p(E)=E_T`; every target config is an image);
4. unique anchored extension lifting (UEL) over every nonempty source
   configuration and base one-event extension consistent with the local order;
5. *proper* adds local-history isomorphism `H_S(x)≅H_S(y)` whenever
   `p(x)=p(y)` (root- and label-preserving).
The weak set-only ACF drops local orders and condition 2; both labelled and
label-forgetting readings are enumerated because T7's written D2 includes `λ`
while its reported exhaustive counts are label-forgetting.

---

## 2. Exact results `[C]`

`conflict_coverings.py` (stdlib only, deterministic, ~6.7 s) writes
`results.json`; all 19 independent checks pass; 15 unittest tests pass.

### 2.1 Oriented conflict, heredity, and the R6 caveat

- R6's stored conflict for the cross-sheet cover has only ordered pairs
  `((i,x),(j,y))` with `i<j`: it is **not symmetric** but is
  **orientation-closed**; `sym(R)` is **hereditary** and **equals the derived
  conflict** from configurations (16 unordered/32 ordered pairs for `F_2`).
  The committed R6 `conflict_hereditary=False` was a serialization-orientation
  artifact, not a conflict-heredity failure.
- Minimal obstruction: chain `a<b<c` with symmetric `a#b` fails heredity
  (`a#b` with `a<b` forces `b#b`; `a#b,b<c` requires `a#c`); conflict-free
  downsets are only `∅,{a}`, so `b,c` are dead events.
- **R6 canonical-code bug found and corrected.** Wave-3 R6's `past_view_code`
  encoded only order bits `i<j` in the chosen permutation order; when the root
  of a past is maximal, reverse topological permutations make every order bit
  zero, so non-isomorphic rooted posets collapse. R7 encodes full directed
  adjacency bits. R6's explicit `view_isomorphism_witness` checked both
  directions, so its committed isomorphism claims are unaffected; only the
  canonical equality check was degenerate. R6's committed `results.json` is
  not edited here (scope).
- On prime fabrics, for live events derived conflict equals the hereditary
  symmetric conflict (checked on `F_2,F_3`).

### 2.2 R6 cross-sheet covers: twins but not strong conflict fibrations

`F_2` (8 events) and `F_3` (12 events) have 11 and 16 configurations
(`1+s·5` formula), every event's rooted past view (exact code + explicit
bijection) equals its base image's view, and both are order-disconnected (one
causal component per sheet) but conflict-graph connected. Both are **order
fibrations** and **weak conflict fibrations** (unique conflict lift is vacuous
since the base has no conflict), but **not strong conflict fibrations**:
intra-fibre cross-sheet conflicts map to `b#b` (false in the base). `F_2` has
8 ordered intra-fibre conflict pairs; witness `(1,b)#(0,b) ↦ b#b`. This is an
emergent-conflict obstruction. The T6 4-crown/8-crown control is an order
fibration and a strong conflict fibration (conflict-free).

**Minimum past-view base of the R6 covers `[C]`.** Exhaustive over all 962
finite conflict fabrics on `1..4` events (`1,4,41,916` by size; posets ×
hereditary conflict relations): no fabric of size `1,2,3` admits a surjective
past-view fibration from `F_2` or `F_3`; size 4 has 12 labelled admitting
fabrics in **1 isomorphism class** — the 4-event diamond. Unique minimum base
size 4 for both covers.

### 2.3 Rooted non-hereditary branching structures `B`, `P`, `V`

All three families pass the exact Baldan–Raffaetà checks: strict-poset
configurations, prefix-closed, coherent, `E=⋃Conf`, `∅∈Conf`; event-set
families are non-hereditary (`B`: `{r,c}∈Conf` but `{c}∉Conf`). `B` has unique
minimal event `r`; `P` is rooted as a configuration structure but has **two
minimal events** `r0,r1` (so T6 rooted-poset rigidity does not apply). Derived
conflict is symmetric/irreflexive but not hereditary:
- `B`: `b#c`, `b<e` in `{r<b<e}`, yet `c,e` co-occur in `{r<c<e}`.
- `P`: `b0#c1`, `b0<e0` in `{r0<b0<e0}`, yet `c1,e0` co-occur in
  `{r1<c1<e0}`; `P` has 32 ordered derived-conflict pairs.
Thus global hereditary conflict lifting is unavailable; ACF lifts
configurations/histories locally.

### 2.4 Connected proper conflict cover twin `P→B`

`p(r_i)=r, p(b_i)=b, p(c_i)=c, p(e_i)=e` is a **proper labelled ACF** (all
conditions 1–5; also proper label-forgetting and weak set-only), fibres all
size 2. `B`: 4 events, 6 configurations, 2 maximal histories. `P`: 8 events,
11 configurations, 4 maximal histories, connected co-occurrence graph (8
vertices, 12 edges), valid sheet-swap automorphism `i↔1-i` preserving labels
and configurations. Every one of the 8 `P` events has the same labelled
rooted-history profile as its `B` image.

**Correction to T7 Theorem 1(3).** With labels, `Hist_B(b)={r<b}` and
`Hist_B(c)={r<c}` differ; T7's sentence equating all four branch profiles to
`{r<b}` is label-imprecise. `Hist_B(e)` has **two** labelled 3-chains
(`r<b<e`, `r<c<e`) and **one** unlabelled isomorphism class. T7's "one
isomorphism class" is true only after forgetting labels; condition 5
(within-fibre isomorphism) still holds.

### 2.5 Weak vs proper base for `V`; T7 label ambiguity

`p_V=(r0,r1,b0,b1,c0,c1,e0,e1)↦(0,0,1,2,2,1,2,1)`:
- weak set-only **unlabelled**: valid (`V` is a 3-event weak base);
- weak set-only **labelled**: invalid — fibres `{b0,c1,e1}` and `{b1,c0,e0}`
  mix labels `b,c,e`, violating T7 D2 condition 1. `V` is a base only when
  labels are dropped, contrary to T7's unqualified wording;
- poset carrier (labelled or unlabelled): invalid — `r0<b0<e0` and
  `r1<b1<e1` both map to `{0,1,2}` with opposite local orders `0<1<2` and
  `0<2<1` (condition 2 fails).

### 2.6 Minimum-base enumeration

All set partitions of `P` (Bell 8=4140), `B` (15), `V` (5) are tested; counts
are isomorphism classes by target size.

| variant | `P` iso counts | T7 match |
|---|---|---|
| weak set-only unlabelled | `{3:1,4:3,5:4,6:5,7:3,8:1}` | exact |
| weak set-only labelled | `{4:1,5:1,6:3,7:3,8:1}` | no |
| poset local-order unlabelled | `{4:1,5:2,6:3,7:3,8:1}` | — |
| poset local-order + unlabelled Hist | `{4:1,5:2,6:3,7:3,8:1}` | exact (T7 proper) |
| proper labelled (labels+orders+labelled Hist) | `{4:1,5:1,6:3,7:3,8:1}` | no |

`B` and `V` are self-prime in every variant (only their own base), so `P` has
two non-isomorphic weak-prime bases `B` (4 events) and `V` (3 events). By
event count, unique minimum base is `V` (size 3) under weak unlabelled ACF,
and `B` (size 4) under poset/proper ACF in both labelled and unlabelled
readings. T7's proper counts are reproduced **only** with labels forgotten;
enforcing the written label-preserving D2 reduces size-5/size-6 counts but
leaves unique minimum base `B` and self-primality of `B,V` unchanged. In this
example the Hist condition adds no further restriction beyond the other
conditions.

---

## 3. What changed relative to T6/T7/R6

1. **R6 caveat resolved, not merely flagged:** oriented storage is
   orientation-closed; `sym(R)` is hereditary and equals derived conflict.
2. **R6 past views:** canonical code bug identified (order bits `i<j`);
   corrected in R7. R6's explicit bijection witnesses remain valid.
3. **R6 covers classified:** order + weak conflict fibration, not strong
   conflict fibration; emergent intra-fibre conflict witness; unique minimum
   past-view base (diamond) exhaustively verified.
4. **T7 `P→B` verified exactly** as proper ACF with connectedness, sheet-swap
   symmetry, and corrected labelled profile statement.
5. **T7 `p_V` and proper counts qualified:** `V` is a base only in the
   unlabelled weak set-only reading; strict labelled D2 rejects it on mixed
   label fibres, and proper-base counts differ in size 5 unless labels are
   forgotten. The headline conclusions (proper minimum base unique `B`;
   weak-prime non-uniqueness `B,V`) survive both readings.

---

## 4. Open gaps and residual risks

- Finite only; no general minimum-base uniqueness theorem; no infinite or
  locally finite conflict covering theory; no observer-architecture recovery
  of the proper base.
- ACF is strictly stronger than Baldan–Raffaetà foldings (unique vs
  existential lifts); minimum base is not identified with minimal folding
  quotient.
- Exhaustive ACF counts are over partitions of the fixed finite `P,B,V`, not
  a classification over all fabrics.
- R6 committed `results.json` still contains degenerate canonical past-view
  order codes (not edited per scope); R6's explicit bijection checks are
  unaffected.
- No physical, quantum-gravity, dimensional or agency claim; no novelty claim
  for graph fibrations, poset event structures/foldings, or prime/asymmetric/
  flow event structure conflict definitions.

---

## 5. Primary-source evidence

**[P] P. Baldan and A. Raffaetà, "Minimisation of Event Structures",
arXiv:1907.07042v1 (16 Jul 2019), 33 pp.; FSTTCS 2019, LIPIcs 150,
30:1–30:15, DOI 10.4230/LIPIcs.FSTTCS.2019.30.** PDF fetched and read this
pass (`https://arxiv.org/pdf/1907.07042`): Def. 1 (family of posets, prefix
order, coherence) p. 4; Def. 2 (poset event structure) p. 4; Def. 3 (history
`C[x]`) p. 5; Def. 6–7 (prime event structure; `#` irreflexive symmetric
hereditary w.r.t. causality; configurations conflict-free causally closed)
p. 6; Def. 8 (asymmetric event structure, oriented conflict `↗`, conditions
1–4) p. 7; Def. 10 (flow event structure, non-hereditary conflict,
disjunctive causes) pp. 8–9.

**[S/W4] P. Boldi and S. Vigna, "Fibrations of Graphs", *Discrete
Mathematics* 243 (2002) 21–66.** Search snippets read this pass confirm graph
fibration = unique arc lifting (Def. 2.1) and unique minimum base of minimal
fibrations (Thm. 4.3/minimum-base theorem); full page locators inherited from
Wave-4 T7 `[P1]`, not independently re-fetched here. Used only as prior-art
analogy; no graph theorem is transferred.

Winskel's original prime/asymmetric event structure definitions were read
through Baldan–Raffaetà Def. 6–10 `[P]`; Winskel's chapter was not fetched
this pass.

---

## 6. Reproducibility

From
`experiments/computation_as_spacetime/wave4/R7_conflict_coverings/`:

```bash
python3 conflict_coverings.py
python3 -m unittest -v test_conflict_coverings.py
```

`conflict_coverings.py` writes deterministic `results.json` (~51 KB) with
19 independent checks all `True`; `test_conflict_coverings.py` runs 15 tests
in ~6.8 s, all passing.
