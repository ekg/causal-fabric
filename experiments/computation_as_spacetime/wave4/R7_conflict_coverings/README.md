# R7 — Conflict-fabric fibrations and covering twins (Wave 4)

Exact finite experiment for Wave-4 T7 and the Wave-3 T6/R6 conflict-fibration
questions: definitions of past views, conflict heredity vs oriented conflict,
lifting/minimum base, and explicit finite covering twins or obstructions.

**Evidence labels.** `[D]` definition/proof/obstruction; `[C]` exact finite
computation committed here (`results.json`, tests); `[P]` primary source read
this pass; `[W3]/[W4]` inherited result from Wave-3/Wave-4 notes; `[OPEN]`.

## Files

- `conflict_coverings.py` — self-contained stdlib-only experiment; writes
  `results.json` next to itself.
- `test_conflict_coverings.py` — 15 unittest checks (independent route
  recomputations plus assertions on `results.json`).
- `results.json` — exact computed results (deterministic, ~51 KB).
- `README.md` — this file.

Run from this directory:

```bash
python3 conflict_coverings.py
python3 -m unittest -v test_conflict_coverings.py
```

## Carriers and exact definitions

### A. Prime conflict fabric

`F = (E, <, #)` with `E` finite, `<` a strict partial order, `#` symmetric,
irreflexive and **hereditary**:

\[
x \# y \ \land\ y < z \implies x \# z
\]

(by symmetry the dual rule on the left coordinate holds too). Configurations
are the **conflict-free downsets**:
\(\mathrm{Conf}(F)=\{C\subseteq E: C \text{ downward closed},\ \forall x\ne y\in C:\neg(x\#y)\}\).
The family contains \(\varnothing\), is left-closed under causal past, and is
**not hereditary** as a set system: e.g. in the diamond base `{a,b}` is a
configuration but `{b}` is not. This matches a prime event structure
(Baldan–Raffaetà 2019, Def. 6–7 p. 6 `[P]`), with its configuration carrier
viewed as a family of posets (Def. 1–2 p. 4 `[P]`).

**Past view.** For \(e\in E\), \(v_F(e)=(\downarrow e, <|, \#|, e)\), the
rooted past fabric with root `e`; two views are equal exactly when there is a
root-preserving bijection preserving and reflecting order and conflict.
`past_view_code` computes an exact canonical code (root first, all
permutations of the remaining past, full directed order-adjacency bits).

### B. Poset event structure (non-hereditary configurations, branching/conflict)

`S = (E, Conf(S), λ)` with `Conf(S)` a **coherent, prefix-closed** family of
finite labelled posets and `E = ⋃Conf(S)` (Baldan–Raffaetà Def. 1–2 p. 4
`[P]`). Prefix order: \(C_1\sqsubseteq C_2\) iff \(C_1\subseteq C_2\) and for
all \(x_1\in C_1,x_2\in C_2\), \(x_2\le_{C_2}x_1\) implies
\(x_2\in C_1\) and \(x_2\le_{C_1}x_1\); coherent means every pairwise
compatible subset has an upper bound. The event-set family is not hereditary:
`{r<b}` is a configuration but `{b}` is not.

**Derived conflict.** \(x\#_S y\) iff no configuration contains both `x` and
`y`. It is symmetric and irreflexive but need not be hereditary with respect to
the union of local causal orders.

**Past view / rooted-history profile.**
\(H_S(x)=\{C[x]: C\in\mathrm{Conf}(S),\ x\in C\}\), where
\(C[x]=\{z\in C: z\le_C x\}\) with restricted local order (Def. 3 p. 5
`[P]`), compared up to root- and label-preserving poset isomorphism. Both
labelled and label-forgetting canonical codes are recorded.

### C. Heredity vs oriented conflict

- **Stored oriented conflict** `R` is any binary relation; the conflict it
  denotes is `# = sym(R) = R ∪ R^{-1}`.
- **Symmetric heredity** is the standard condition on `#` above.
- **Orientation closure** is the stronger per-oriented-pair condition on `R`:
  for every `(a,b) ∈ R`, `b < c ⇒ (a,c) ∈ R` and `a < c ⇒ (c,b) ∈ R`. It
  implies symmetric heredity of `sym(R)` but neither requires symmetry nor
  equals it.
- Prior art: asymmetric event structures (Baldan–Raffaetà Def. 8 p. 7 `[P]`)
  use an oriented conflict `↗` with `x<y ⇒ x↗y`, `x↗y ∧ y<z ⇒ x↗z`, plus
  acyclicity and closure conditions; flow event structures (Def. 10 pp. 8–9
  `[P]`) make conflict non-hereditary and allow disjunctive causes. No novelty
  is claimed for these notions.

### D. Fibrations on prime fabrics

- **Order fibration:** surjective `p:F→B`, order monotone, with unique lower
  and upper order lifts, including reflexive base equality `b=p(x)` (so
  same-fibre causal relations are forbidden as well as distinct-base ones).
- **Weak conflict fibration:** order fibration + unique conflict lift: for
  every `x` and base `b # p(x)`, a unique `y` over `b` with `x # y`. No
  monotonicity of conflict is required.
- **Strong conflict fibration:** weak conflict fibration + weak conflict
  monotonicity `x # y ⇒ p(x) # p(y)`. This forbids intra-fibre conflicts and
  hence rejects any cover whose fibres carry emergent conflicts.

### E. Anchored configuration fibration (ACF) and minimum base

For poset event structures `S→T`, following Wave-4 T7 D2 with its conditions
made explicit:

1. strong configuration morphism: `λ_T∘p = λ_S`; `p` injective on every
   configuration `C`; induced local poset `p(C)` belongs to `Conf(T)`;
2. order well-definedness: configurations with the same image event set
   induce the same local order;
3. base coverage: every target configuration equals `p(C)` and every target
   event is in the image;
4. unique anchored extension lifting (UEL): for every nonempty source
   configuration `C` and base one-event extension `D` of `p(C)` (same order
   restricted to `p(C)`), there is a unique `e∉C` with `p(e)=D\p(C)` whose
   extension of `C` is a source configuration mapping to `D`;
5. **proper** adds local-history isomorphism: `H_S(x)≅H_S(y)` (root- and
   label-preserving) whenever `p(x)=p(y)`.

The **weak** set-only ACF drops local orders and condition 2; it may be
labelled or label-forgetting. A **base** of `S` is a target of an ACF; a
**minimum base** has least event count. Because D2 explicitly includes labels
while T7's reported counts are label-forgetting, both readings are enumerated.

## Finite objects

- **R6 diamond base:** `a<b, a<c, b<d, c<d, a<d`, conflict empty. 4 events,
  6 conflict-free downsets.
- **R6 cross-sheet covers** `F_s` (`s=2,3`): `s` order-disjoint copies of the
  diamond; stored conflict only for sheet `i<j`; intended symmetric conflict
  is complete between different sheets.
- **T6 crown control:** 4-crown / 8-crown order fibration, conflict-free.
- **T7 base `B`** (4 events, root `r`): configurations `∅, {r}, {r<b}, {r<c},
  {r<b<e}, {r<c<e}`; `b,c` are conflicting alternatives and `e` has
  disjunctive causes `b` or `c`; unique least event `r`.
- **T7 cover `P`** (8 events): two sheets `r_i,b_i,c_i,e_i` (`i=0,1`) with
  sheet-crossing reconvergence triples `r0<b0<e0`, `r1<b1<e1`,
  `r1<c1<e0`, `r0<c0<e1` (four maximal histories). Fibres of `p:P→B` are
  `{r0,r1}`, `{b0,b1}`, `{c0,c1}`, `{e0,e1}`. `P` has two minimal events
  `r0,r1`, so T6 rooted-poset rigidity does not apply.
- **T7 `V`** (3 events): `u<v`, `u<w`, configurations `∅,{u},{u<v},{u<w},
  {u<v,w}`.

## Exact results `[C]`

`conflict_coverings.py` runs in ~7 s and writes `results.json`; the 19
independent checks in `results.json` all pass; 15 unittest tests pass.

### 1. Oriented conflict vs heredity (resolves the R6 caveat)

- R6's stored relation with only `i<j` is **not symmetric** but is
  **orientation-closed** (`True`); its symmetrization is **hereditary**
  (`True`) and **equals the derived conflict** from configurations (32 ordered
  pairs in `F_2`; `F_2` has 16 cross-sheet unordered pairs). The committed
  R6 `conflict_hereditary=False` flag was a serialization-orientation
  artifact, not a heredity failure.
- Minimal obstruction: chain `a<b<c` with conflict `a#b` fails symmetric
  heredity (`a#b` with `a<b` forces `b#b`; also `a#b, b<c` requires `a#c`);
  under conflict-free downsets only `∅,{a}` survive, so `b,c` are dead events.
- **Code correction:** Wave-3 R6's `past_view_code` encoded only order bits
  `i<j` in the chosen permutation order; for a maximal root, reverse
  topological permutations make every order bit zero, so the canonical code
  did not distinguish non-isomorphic rooted posets. R7 uses full directed
  adjacency bits. R6's explicit `view_isomorphism_witness` checked both
  directions, so its committed isomorphism claims are unaffected; only the
  canonical-code equality check was degenerate.
- On prime fabrics, for live events derived conflict equals the hereditary
  symmetric conflict (checked on `F_2,F_3`).

### 2. R6 cross-sheet covers: cover twins, but not strong conflict fibrations

| cover | events | configs | order components | past views = base image | order fibration | weak conflict fibration | strong conflict fibration |
|---|---:|---:|---:|---|---|---|---|
| `F_2` | 8 | 11 | 2 | all 8 | yes | yes | **no** |
| `F_3` | 12 | 16 | 3 | all 12 | yes | yes | **no** |

- Configurations satisfy `1 + s(nonempty base configs) = 1 + s·5 = 11,16`.
- Every event's rooted past view (exact canonical code + explicit bijection)
  equals its base image's view. `F_2,F_3` are order-disconnected (one causal
  component per sheet) but conflict-graph connected.
- They are weak conflict fibrations (unique conflict lift is vacuous because
  the base has no conflict), but **not strong**: cross-sheet conflicts in the
  same base fibre violate weak conflict monotonicity. `F_2` has 8 ordered
  intra-fibre conflict pairs; witness `(1,b)#(0,b)` maps to `b#b`, false in
  the base. This is an **emergent conflict** obstruction for any fibration
  that reflects/monotonically preserves conflict.
- T6 4-crown/8-crown control: order fibration `True`, strong conflict
  fibration `True` (conflict-free).

**Minimum past-view base of the R6 covers.** Exhaustive over all 962 finite
conflict fabrics on `1..4` events (`1, 4, 41, 916` by size; posets ×
hereditary conflict relations): no fabric of size `1,2,3` admits a surjective
past-view fibration from `F_2` or `F_3`; size 4 has 12 labelled admitting
fabrics forming **1 isomorphism class**, the 4-event diamond. Hence both
covers have a unique minimum base of size 4 `[C]`.

### 3. Rooted non-hereditary branching/conflict structures `B`, `P`, `V`

- `B,P,V` satisfy the exact Baldan–Raffaetà family properties: every
  configuration is a strict poset, prefix-closed (`True`), coherent (`True`),
  `E=⋃Conf` and `∅∈Conf`. All three event-set families are **non-hereditary**
  (explicit witness for `B`: `{r,c}` configuration but `{c}` is not).
- `B` has unique minimal event `r` in all nonempty configurations; `P` is a
  rooted configuration structure but has **two minimal events** `r0,r1` and
  no event in all nonempty configurations.
- Derived conflict is symmetric and irreflexive but **not hereditary**:
  - `B`: `b#c`, `b<e` holds in `{r<b<e}`, yet `c,e` co-occur in `{r<c<e}`.
  - `P`: `b0#c1`, `b0<e0` holds in `{r0<b0<e0}`, yet `c1,e0` co-occur in
    `{r1<c1<e0}`. `P` has 32 ordered derived-conflict pairs.
  Hence conflict lifting cannot be a global hereditary `#`-fibration; ACF
  lifts configurations/histories locally.

### 4. The connected conflict covering twin `P→B`

- `p(r_i)=r, p(b_i)=b, p(c_i)=c, p(e_i)=e` is a **proper labelled ACF**
  (all conditions 1–5; also proper with label-forgetting histories and weak
  set-only). All fibres have size 2.
- `B` has 4 events, 6 configurations, 2 maximal histories; `P` has 8 events,
  11 configurations, 4 maximal histories, and a **connected co-occurrence
  graph** (8 vertices, 12 edges).
- Every one of the 8 `P` events has exactly the same labelled rooted-history
  profile as its `B` image. `P` has a valid sheet-swap automorphism
  `i ↔ 1-i` preserving labels and all configurations; the two sheets are
  indistinguishable to any event-local history observer.
- **Profile precision / correction to T7 Theorem 1(3):** with labels,
  `Hist_B(b)={r<b}` and `Hist_B(c)={r<c}` differ, so T7's sentence equating
  all four branch profiles to `{r<b}` is label-imprecise. `Hist_B(e)` has
  **two** labelled 3-chains (`r<b<e`, `r<c<e`) and **one** unlabelled
  isomorphism class. T7's "one isomorphism class" holds only after forgetting
  labels; condition 5 (within-fibre isomorphism) still holds.

### 5. Weak vs proper base for `V`, and T7 label ambiguity

Map `p_V=(r0,r1,b0,b1,c0,c1,e0,e1)↦(0,0,1,2,2,1,2,1)`:

- `weak_set_unlabelled`: **valid** (so `V` is a 3-event weak base of `P`).
- `weak_set_labelled`: **invalid** — fibres `{b0,c1,e1}` and `{b1,c0,e0}`
  mix labels `b,c,e`; T7 D2 condition 1 (`λ_B∘p=λ_P`) fails. Thus `V` is a
  base only if labels are dropped, contrary to T7's unqualified wording.
- `poset_unlabelled` and `poset_labelled`: **invalid** — source
  configurations `r0<b0<e0` and `r1<b1<e1` both map to event set `{0,1,2}`
  with opposite induced local orders `0<1<2` and `0<2<1` (condition 2 fails;
  the latter is not even a `V` configuration).

### 6. Minimum-base enumeration for `P`, `B`, `V`

All set partitions of `P` (Bell 8 = 4140), `B` (15), `V` (5) are tested.
Counts are isomorphism classes by target size.

| variant | `P` iso counts | matches T7? |
|---|---|---|
| weak set-only, unlabelled | `{3:1, 4:3, 5:4, 6:5, 7:3, 8:1}` | **yes** (T7 exact) |
| weak set-only, labelled | `{4:1, 5:1, 6:3, 7:3, 8:1}` | no |
| poset local-order, unlabelled | `{4:1, 5:2, 6:3, 7:3, 8:1}` | — |
| poset local-order + unlabelled Hist | `{4:1, 5:2, 6:3, 7:3, 8:1}` | **yes** (T7 proper) |
| **proper labelled** (labels + orders + labelled Hist) | `{4:1, 5:1, 6:3, 7:3, 8:1}` | no |

- `B` and `V` are self-prime in every variant: their only base is themselves
  (`B` size 4, `V` size 3), so `P` has the two non-isomorphic weak-prime bases
  `B` (4) and `V` (3).
- By event count, the unique smallest base of `P` under weak unlabelled ACF
  is `V` (size 3, one iso class). Under poset/proper ACF (with or without
  labels) the unique minimum base is `B` (size 4, one iso class). Proper
  labelled ACF has 9 valid partitions; proper unlabelled Hist has more; the
  Hist condition is implied by the other conditions in this example.
- T7's reported proper counts are reproduced **only** when labels are
  forgotten; enforcing the written label-preserving D2 reduces the size-5 and
  size-6 counts but leaves the unique minimum base `B` and self-primality of
  `B,V` unchanged.

## What this experiment establishes / does not

Established exactly `[C]`:

1. a resolved definition of oriented vs symmetric conflict heredity, the R6
   caveat, and a minimal non-hereditary obstruction with dead events;
2. exact separation of weak vs strong conflict fibrations: the R6 cross-sheet
   cover twins are weak/order fibrations but not strong conflict fibrations,
   with emergent intra-fibre conflicts; the T6 crown control is strong;
3. exact minimum past-view base for the R6 covers (unique 4-event diamond,
   exhaustive over all 962 fabrics on ≤4 events);
4. exact ACF verification of the connected rooted conflict cover twin
   `P→B`, its connectedness, sheet-swap symmetry, and identical rooted-history
   profiles for every event;
5. non-heredity of derived conflict in rooted non-hereditary branching
   structures `B,P`, obstructing global hereditary conflict lifting;
6. exact weak/proper/labelled minimum-base tables and the label-preservation
   qualification of T7's `p_V` and proper counts.

Open / residual risks:

- finite only; no general minimum-base uniqueness theorem, no infinite or
  locally finite covering theory, no observer-architecture recovery result;
- ACF is stronger than Baldan–Raffaetà foldings (unique lifts vs existential
  lifts); no claim that minimum base equals minimal folding quotient;
- the R6 past-view canonical-code bug did not affect R6's explicit bijection
  witnesses, but the committed R6 `results.json` retains degenerate canonical
  order codes (not edited here per scope);
- no physical, quantum-gravity, dimensional or agency claim; no novelty claim
  for graph fibrations (Boldi–Vigna), poset event structures/foldings
  (Baldan–Raffaetà), or conflict heredity/flow/asymmetric event structures
  (Winskel; Baldan–Raffaetà).

## Primary-source evidence

- `[P]` P. Baldan and A. Raffaetà, "Minimisation of Event Structures",
  arXiv:1907.07042v1 (16 Jul 2019), 33 pp.; FSTTCS 2019, LIPIcs 150,
  30:1–30:15, DOI 10.4230/LIPIcs.FSTTCS.2019.30. PDF fetched and read this
  pass: Def. 1 (family of posets, prefix order, coherence) p. 4; Def. 2
  (poset event structure) p. 4; Def. 3 (history `C[x]`) p. 5; Def. 6–7
  (prime event structure; `#` irreflexive symmetric hereditary; configurations
  conflict-free causally closed) p. 6; Def. 8 (asymmetric event structure,
  oriented conflict `↗`, conditions 1–4) p. 7; Def. 10 (flow event structure,
  non-hereditary conflict, disjunctive causes) pp. 8–9.
- `[S/W4]` P. Boldi and S. Vigna, "Fibrations of Graphs", *Discrete
  Mathematics* 243 (2002) 21–66: graph fibration = unique arc lifting
  (Def. 2.1), unique minimum base for minimal fibrations (Thm. 4.3). Search
  snippets read this pass; full page locators inherited from Wave-4 T7
  `[P1]`, not independently re-fetched here. Used only as prior-art analogy;
  no graph theorem is transferred.
- Winskel prime/asymmetric/flow definitions are read through Baldan–Raffaetà
  Def. 6–10 `[P]`; Winskel's original chapter was not fetched this pass.
