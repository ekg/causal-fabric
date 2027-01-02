# W8-B — Uniform finite local-rule (ULRF) generativity: the context-free / one-stack boundary, a chain-selection correction, and an explicit finite non-regular ULRF table

*Wave-8 lane W8-B, research-worker note. Timeboxed cycle. Read `DIRECTION.md`, `notes/computation_as_spacetime/wave8/WAVE8_BRIEF.md`, `notes/computation_as_spacetime/wave7/W7-A_ulrf_generativity.md`, `notes/computation_as_spacetime/wave6/W6-D_conflict_generativity.md`, `notes/computation_as_spacetime/wave6/W6-B_cofinal_accumulation.md`, and the relevance excerpts of `wave5/T15_generativity_semantics_presentability.md` and `wave5/T3_conflict_generativity_boundary.md` in this pass. Only new Wave-8 files were created by this lane: this note and `experiments/computation_as_spacetime/wave8/W8_B_ulrf/`. No prior file was modified; no commit; no staged files.*

**Evidence tags.** **[P]** primary source fetched and read in this pass at the cited locators; **[P→]** prior lane's verified primary source cited as such, not re-fetched this pass; **[W7-A]/[W6-D]/[W6-B]/[W5]** prior-wave result read in this pass; **[D]** definition, theorem, proof, construction or correction of this note; **[E]/[H]** exact finite computation in the lab / independent test recomputation; **[O]** open. **Audit revision:** edited after the independent Wave-8 adversarial review to replace the overly strong globally injective branch-label requirement in D1(1) by per-phase injectivity (consistent with `E1`'s shared labels) and to clarify the 13-token alphabet; see `W8_AUDIT_FIXES.md`.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for *sustained generative* computation — distinctions maintained, transformations continuing, new organization arising and interacting without annihilation — rather than one-shot computation, static persistence, universal simulation of a supplied program, or noise? Wave 7's W7-A left the positive uniform finite local-rule (ULRF) table for conflict-robust positive-rate `GA^{∀∞∃}` conditional: it proved exact boundaries for bounded simultaneous volume (B1), bounded static interface under H2 (B2), finite-control/regular branch language (B3), no-dead-end effective rules (B4), and deterministic rules (B6), exhibited the explicit two-rule `C4` separating existential from conflict-robust semantics, and recorded `O-W7A-1` (no verified positive table) and `O-W7A-3` (one-stack/pushdown boundary open). W8-B asks: either serialize/verify a concrete finite positive table, or prove a **stronger exact impossibility/boundary for a named bounded class**. This lane takes the second disjunct, and additionally supplies an explicit serialized finite ULRF table for the strictness witness.
2. **Alternatives and assumptions held open.** Carriers: finite semi-Thue rewriting with branch rules (`ULRF` of W7-A D1). Intended semantics: **graded canonical progressive chains** `Ch^gr` (one record-bearing module per branch stage; no skipping of stages), not the literal unrestricted `Ch` of W5 T15 D1; we prove in Remark 2.2 that the unrestricted reading degenerates and record the discrepancy. Type map: growing-interface canonical record/port tables with decidable equality (`W6-D D3`, `W7-A D3`). Named classes: branch-deterministic phase-terminating `ULRF`, `ULRF_FC` (finite-control/regular; W7-A), `ULRF_CF` (ω-context-free branch language; new), `ULRF_1C` (one-counter; subclass), `ULRF_UP` (branch language contains an ultimately periodic word; new master class), `ULRF_UNB` (unbounded effective; W7-A). No global clock, metric, dimension, lattice, topology, physical substrate, oracle or stream is installed; a rewriting ULRF is a declared mathematical carrier, not a physical model.
3. **What counts as advance, boundary, or failure.** Advance: an exact boundary theorem excluding a strictly larger named class (`ULRF_CF`, equivalently one-stack/pushdown branch languages; includes all regular branch languages) from conflict-robust `GA^{∀∞∃}`/`NGA^{∀∞∃}`; the sharp identification that the conditional positive branch space `R_c` is **not** ω-context-free; a precise semantic correction (graded vs unrestricted chains); and an explicit finite table `E1` with machine-checked finite prefixes whose branch language is ω-context-free but not ω-regular. Boundary: the named dropped hypotheses (regular → context-free; branch-determinism/phase-termination; graded-chain reading; computable type map). Failure: claiming a verified positive ULRF table without one; counting finite checks/theorems as progress on the central question; conflating a computable tree index with a local table; installing non-context-free power into "one stack".
4. **Avoiding proxy progress.** The load-bearing content is: (i) the lasso boundary lemma (`ULRF_UP` fails robust positive rate); (ii) the Cohen–Gold corollary that `ULRF_CF ⊆ ULRF_UP`, hence fails; (iii) the strictness witness `E1 ∈ ULRF_CF \ ULRF_FC` and the `R_c ∉ ω-CFL` corollary; (iv) the chain-selection correction, which is a genuine logical defect in the literal inherited semantics; (v) the serialized finite table and finite-prefix checks. The lab computes finite trees only and does not compute `K`, randomness, noncomputability, or any infinite branch limit.
5. **Unresolved and redirection.** The positive ULRF table `O-W7A-1` is **not** closed here. W8-B narrows where it must live: any positive ULRF has no ultimately periodic branch and, by the `R_c` corollary, a **non-context-free** branch language, and its branch/control structure must exceed one stack (two stacks/queue/Turing-complete control are not excluded). Still open: `ULRF_UNB` positive table; whether a two-stack/queue-restricted ULRF class can be bounded; exact class of branch languages realizable by finite ULRFs; `ULRF_CF` without branch-determinism; the organization criterion (W7-F/W6-B). No theorem here excludes `ULRF_UNB`.

---

## 1. Inherited framework, conventions, and scope

We use W7-A's ULRF tuple `𝔘=(Γ,R,ℬ,s_0,τ)` (W7-A D1): finite alphabet `Γ`, finite rule set `R` of bounded LHS/RHS words applied at every site, branch rules `ℬ ⊆ R`, finite seed `s_0`, type map `τ`; histories are finite one-step rewrite sequences from `s_0`; `Max_∞(𝔘)` is the set of infinite histories; dead ends are finite histories with no extension. The semantics are W7-A D4 (`∃∃`, `∀∞∃`, `∀max`, `det`, `act`), with the **graded canonical chain** reading fixed in §2.2 below. The growing-interface operational type at a branch phase with record `w` is the canonical `|w|`-entry constant table `v_w`; the record alphabet is finite (`{0,1}` in `C4`, `{0,1,2}` in `E1`), and in the lab the type code is the self-delimiting binary code `e(v_w)=1^{2|w|}0\,\iota(w)` with `0↦00, 1↦01, 2↦10`; equality of canonical tables is decidable and the arity is read off from the code.

**Scope.** W8-B does not reopen W7-A B1–B4/B6. It strengthens the finite-control boundary B3 by replacing its regular-branch-language hypothesis with an **ω-context-free** (one-stack/pushdown) hypothesis, and it records a semantic correction without which the `∀∞∃` definitions are degenerate. It does not serialize a positive `GA^{∀∞∃}` table; see §5.

---

## 2. Definitions

### 2.1 Branch-deterministic phase-terminating ULRFs and branch languages

**D1 (branch-deterministic, phase-terminating ULRF).** An effective ULRF `𝔘=(Γ,R,ℬ,s_0,τ)` is **branch-deterministic and phase-terminating (BDPT)** if:
1. `R=ℬ ⊔ D` is a partition; the finite set `ℬ` of branch rules carries a labelling `lab:ℬ→Λ` into a finite label set `Λ` (in examples, `lab` records the appended symbol; labels need not be globally injective across different branch phases), and **at every fixed branch phase** the branch rules applicable there have pairwise distinct labels. (Only this per-phase injectivity is used: a phase plus its applicable labels determines the unique rule. The earlier wording requiring a globally injective `lab` was too strong and is not satisfied by `E1`, where label `1` occurs on branch rules at two different phases.)
2. At every reachable word one of the following holds: (a) **deterministic phase**: exactly one one-step rewrite `(r,site)` with `r∈D` is applicable and no branch rule is applicable; (b) **branch phase**: one or more rewrites with rules in `ℬ` are applicable, their labels are pairwise distinct, and no rule in `D` is applicable; (c) **dead end**: no rule is applicable. No mixed or nondeterministic-deterministic word is reachable.
3. **Phase-termination**: from every reachable branch phase, every maximal finite sequence of `D`-steps (not passing through a branch phase) is finite and ends at a branch phase or a dead end. Consequently the deterministic closure between branch phases is total and computable.

**D2 (branch tree and branch language).** For BDPT `𝔘`, define the **branch tree**
`T_B(𝔘) = {λ_0…λ_{n-1} ∈ Λ^* : starting at s_0, for i<n apply at the current branch phase the unique branch rule labelled λ_i, then run deterministic steps to the next branch phase, and the run never reaches a dead end; after n labels the run is at a branch phase}`.
By phase-termination and branch-determinism, membership in `T_B(𝔘)` is decidable (simulate the finite deterministic phases; each halts by clause 3). Define the **branch language** (a closed ω-language over `Λ`)
`B(𝔘) := [T_B(𝔘)] = { λ∈Λ^ω : every finite prefix of λ is in T_B(𝔘) }`.
Then `Max_∞(𝔘) ≠ ∅ ⇔ B(𝔘) ≠ ∅`, and every infinite history of `𝔘` has infinitely many branch events; a branch-label sequence in `B(𝔘)` determines a unique infinite history.

**D3 (named classes and the master class).**
- **`ULRF_UP`** ("ultimately-periodic branch"): effective BDPT ULRFs with computable `τ` for which `B(𝔘)` contains at least one ultimately periodic word `uv^ω`, `u,v∈Λ^*`, `v≠ε`.
- **`ULRF_CF`** (context-free / one-stack boundary class): effective BDPT ULRFs with computable `τ` for which `B(𝔘)` is an **ω-context-free language in the Cohen–Gold sense**: `B(𝔘)=⋃_{i≤k} U_i V_i^ω` with `U_i,V_i⊆Λ^*` context-free (finite union; Cohen–Gold 1977; Thomas §7 Theorem 7.2 p. 163 **[P]**; equivalently generated by a Büchi- or Muller-accepting ω-context-free grammar, equivalently accepted by a nondeterministic Büchi or Muller pushdown automaton; Thomas p. 164 **[P]**, Droste–Dziadek–Kuich Corollary 8 p. 11 **[P]** and §3 p. 5 **[P]**).
- **`ULRF_1C`**: the subclass of `ULRF_CF` whose branch tree is accepted by a one-counter Büchi automaton (a one-counter automaton is a pushdown automaton with a single stack symbol; it is a proper subclass of the pushdown case for finite-word languages; for our no-go only containment in `ULRF_CF` is needed).
- **`ULRF_FC`** (W7-A D5): branch language ω-regular (a finite labelled graph's infinite-path label set). A branch-deterministic phase-terminating member of `ULRF_FC` is in `ULRF_CF`, since regular languages are context-free (Thomas Theorem 1.12 p. 8 **[P]**, Cohen–Gold closure).

**D4 (graded canonical chains `Ch^gr`).** Let `𝔘` have record-growing branch phases: each branch rule appends one record symbol to a fixed record region, and the operational type at the `n`-th branch phase of a history `h` is the canonical table `v_{w_n}` of the record `w_n` of length `n` (so the type arity is `n`). The **canonical module** `A_n(h)` is the causal past in `h` of the `n`-th branch event together with the canonical `n`-entry record table. Define `Ch^gr(𝔘,h) ⊆ Ch(𝔘,h)` to be the set of **graded** progressive chains `(B_0,B_1,…)` in `h` with `τ(B_n)` of arity exactly `n` (for the record-box presentations here this is the singleton `(A_1(h),A_2(h),…)`; in particular no stage skipping). All `∀∞∃`, `∀max`, `det` and `act` statements in this note quantify over `Ch^gr`. Together with the trace code `e` and a fixed universal prefix machine `U`, the innovation rate `ι` is W6-D D4 / W7-A D3.

### 2.2 Chain-selection caveat: why `Ch^gr` is required

**Proposition 2.1 (unrestricted-chain degeneration) [D].** Suppose an effective ULRF `𝔘` has an infinite history `h` whose canonical branch-stage modules `A_1(h)⊏A_2(h)⊏…` have pairwise distinct operational types `τ_n=τ(A_n(h))` with arity/number of entries equal to `n`, and whose type codes allow the arity `n` to be read off effectively. If `Ch(𝔘,h)` is read literally as in W5 T15 D1 (all subsequences `(A_{n_k})` with `n_0<n_1<…` allowed), then:
1. For every noncomputable increasing sequence `(n_k)`, the chain `(A_{n_k})` has a noncomputable trace: if a total computable `f` enumerated codes of `τ_{n_k}` up to `~`, then `k↦arity(f(k))=n_k` would be computable. Hence `NGA` holds on that chain.
2. If `h` is computable (in particular the zero branch of `C4` or of `E1`), there is a noncomputable increasing sequence `(n_k)` with `K(T_m) ≥ m−O(1)` for all `m`, where `T_m=e(τ_{n_0})#…#e(τ_{n_m})`. Indeed take `n_k=2^{r_k}` for a Martin-Löf random binary sequence `r=(r_k)`; the concatenated code `T_m` determines the tuple `(n_0,…,n_m)` and hence `(r_0,…,r_m)`, so `K(T_m) ≥ K(r↾(m+1))−O(1) ≥ m−O(1)`, and the chain has `ι ≥ 1`. Thus `GA` holds on that chain.
3. Consequently, under the literal unrestricted reading, for any effective ULRF whose every infinite history has unbounded distinct type arities (e.g. **`C4`**, **`E1`**, and any growing-interface tree), both `GA^{∀∞∃}` and `NGA^{∀∞∃}` hold **trivially**: every infinite history admits a noncomputable subsequence chain satisfying both. In particular the central W6-D separations (`C4` failing `GA^{∀∞∃}`/`NGA^{∀∞∃}`; `T_c` satisfying them for a substantive reason) would collapse.

**Consequence.** The intended conflict-robust semantics is the graded one: chain index `n` must carry type rank/arity `n`, so a chain cannot manufacture innovation or noncomputability by noncomputably skipping stages. W6-D D3's `ι(p)` and W7-A B1–B4/C4 are literally true under `Ch^gr` and false/trivial under unrestricted `Ch`. We adopt `Ch^gr` in this note and record the discrepancy for the next synthesis; no prior file is edited.

---

## 3. Exact boundary results

**Lemma 3.1 (lasso / ultimately periodic branch boundary) [D].** Let `𝔘` be an effective BDPT ULRF with computable `τ`, graded canonical chains, and `B(𝔘)` its branch language.
1. If `B(𝔘)=∅` then `Max_∞(𝔘)=∅` and `GA^{∀∞∃}(𝔘)`, `NGA^{∀∞∃}(𝔘)`, `GA^{∀max}(𝔘)`, `NGA^{∀max}(𝔘)` all fail by the non-vacuity conjunct.
2. If `B(𝔘)` contains an ultimately periodic word `p=u v^ω∈B(𝔘)` (`u,v∈Λ^*`, `v≠ε`), then the unique infinite history `h(p)` with branch labels `p` is **computable**: simulate the finite prefix `u`, then repeat the finite branch-rule block used for `v`; each branch label determines its branch rule and each deterministic phase terminates effectively (D1 clause 3). The graded canonical trace `t(h(p))` is therefore a total computable sequence of type codes. With a finite program for `𝔘` and for the periodic block, `K(T_n) ≤ L+K(n)+O(1)=o(n)`, so `ι(h(p))=0` and `Comp(t)=true` (computably presented trace). Hence the canonical graded chain in `h(p)` refutes both `GA^{∀∞∃}` and `NGA^{∀∞∃}` (and `GA^{∀max}`, `NGA^{∀max}`); the pointed `det`/`act` predicates fail at `h(p)`.
3. Therefore every `𝔘∈ULRF_UP` without the exceptional case `B=∅` fails robust positive rate; since `ULRF_UP` includes the nonempty-branch cases, **no BDPT ULRF in `ULRF_UP` satisfies `GA^{∀∞∃}` or `NGA^{∀∞∃}`**.

*Proof.* (1) `Max_∞≠∅ ⇔ B≠∅` by D2. (2) Induction on the branch-label sequence using D1; `p` ultimately periodic gives a computable infinite branch-labelled history. The type map is computable from the finite history (or canonical record), so the graded trace is computable; a universal machine with the finite description prints `T_n` from `n` in `L+K(n)+O(1)` bits, `K(n)≤2\log n+O(1)`. The escape to noncomputable chain selection is blocked by `Ch^gr`. (3) Immediate. ∎

**Theorem 3.2 (context-free / one-stack ULRF boundary) [D].** Let `𝔘∈ULRF_CF` (effective, branch-deterministic, phase-terminating, computable `τ`, branch language an ω-context-free language in the Cohen–Gold sense). Then `𝔘` satisfies none of `GA^{∀∞∃}`, `NGA^{∀∞∃}`, `GA^{∀max}`, `NGA^{∀max}`. In particular, no one-stack/pushdown-branch finite local-rule fabric in this class achieves conflict-robust positive-rate generativity. (`GA^{∃∃}` and `NGA^{∃∃}` can still hold: `C4∈ULRF_CF`.)

*Proof.* If `B(𝔘)=∅`, Lemma 3.1(1). Otherwise `B(𝔘)` is a nonempty ω-context-free language. By the Cohen–Gold characterization (Thomas §7 Theorem 7.2 p. 163 **[P]**; Droste–Dziadek–Kuich Corollary 8 p. 11 **[P]**), `B(𝔘)=⋃_{i≤k} U_i V_i^ω` with `U_i,V_i⊆Λ^*` context-free. Since the union is nonempty, choose `i` with `U_i V_i^ω≠∅`; choose `u∈U_i` and `v∈V_i` nonempty (if every word of `V_i` were empty then `V_i^ω=∅`; nonemptiness of `U_iV_i^ω` supplies a nonempty `v∈V_i`). Then `uv^ω∈U_iV_i^ω⊆B(𝔘)` is ultimately periodic. Lemma 3.1(2) gives a computable infinite history with computable graded trace, refuting the four robust predicates. For `∃∃`: `C4` (W7-A §4) is regular-branch hence in `ULRF_CF`, has a full binary branch space, and an incompressible branch has `ι=1` and noncomputable trace, so `GA^{∃∃}` and `NGA^{∃∃}` hold there; the boundary is exactly about the conflict-robust quantifier. ∎

**Corollary 3.3 (inherited and one-counter cases) [D].** (a) Every W7-A `ULRF_FC` member that is branch-deterministic and phase-terminating lies in `ULRF_CF` (regular ω-languages are finite unions of `U_iV_i^ω` with regular, hence context-free, `U_i,V_i`; Thomas Theorem 1.12 p. 8 and Remark 1.17 p. 9 **[P]**); Theorem 3.2 recovers and generalizes W7-A B3. (b) Every one-counter branch language (indeed every deterministic context-free/ω-CFL) is an ω-CFL, so `ULRF_1C` fails the same four predicates. (c) The hypothesis "context-free" cannot be dropped to "effective, closed or computable": W6-B/W7-A's `R_c` tree has a nonempty closed computable branch space with no ultimately periodic branch (see Corollary 3.4).

**Corollary 3.4 (`R_c` is not ω-context-free; location of the positive construction) [D].** Fix a universal prefix machine `U` and `K=K_U`. For every `c` with `R_c={A∈2^ω : ∀n K(A↾n) ≥ n−c}≠∅`, `R_c` is **not** an ω-context-free language. Indeed every `A∈R_c` is Martin–Löf random (Schnorr's theorem; W7-A Thm 7 and Cholak/Downey ledger **[P→]**), hence noncomputable; every ultimately periodic binary word is computable, so `R_c` contains no ultimately periodic word. If `R_c` were a nonempty ω-context-free language, Cohen–Gold would give an ultimately periodic member, a contradiction. Consequently: the branch language of the conditional positive architecture `𝔘_1` (far side `R_1`; W7-A Theorem 7) is **not** context-free, and any finite BDPT ULRF realizing a positive conflict-robust branch space must lie outside `ULRF_CF`; a one-stack/pushdown branch mechanism cannot realize `R_c`. This pinches the open positive compilation exactly: it needs a non-context-free effective closed branch language (e.g. a Turing-complete control/verifier, or at least a non-pushdown mechanism; two stacks or a queue already suffice for universality and are not excluded by Theorem 3.2).

**Remark 3.5 (what the boundary does and does not classify).** Theorem 3.2 is an exact **sufficient boundary**: it excludes a strictly larger named class than regular branch languages and identifies `ULRF_UP` as the master necessary obstruction. It is not a characterization of all failing ULRFs: non-context-free branch languages can also fail (e.g. any closed language containing a computable nonperiodic branch, or `R_c` if a computable branch were added); conversely an effective closed branch language containing no ultimately periodic word is a *necessary* condition for robust positive rate, not sufficient (`R_c` is one such; thin Π⁰₁ classes with dimension 0 are non-context-free closed sets with no periodic branch but fail `GA`; W6-D Thm 3.2). The hard necessity for conflict-robust positive rate remains: no computable/ultimately periodic branch, dead ends, non-regular/non-context-free control, unbounded volume/interface under B1/B2.

---

## 4. Explicit finite non-regular ULRF `E1` (strictness witness, serialized table)

We give a concrete finite BDPT ULRF `E1` with an explicit serialized rule table and seed, proving `ULRF_FC ⊊ ULRF_CF` at the finite-rule level and giving a machine-checkable finite object in the newly bounded class.

**Alphabet and seed.** `Γ={0,1,2,A,$,Q0,Q1,Q2,Q0i,Q0d,Q0z,Q1d,Q1z}` (13 single-token symbols; `Q0i`, `Q0d`, `Q0z`, `Q1d`, `Q1z` are atomic symbols, not substrings of `Q0` or `Q1`—the lab's matching is token-based); seed `s_0 = Q0 $`. The record alphabet is `{0,1,2}`; `A` is a unary one-counter block; `$` is the end marker; `Q0,Q1,Q2` are branch phases; the `Q_i^*` symbols are deterministic intermediates. Branch labels are `0,1,2`: label `1` is shared by `B1` at phase `Q0` and `B3` at phase `Q1`, and label `2` by `B2`, `B4` and `B5`; the lab reports `branch_labels_unique_global=false` and `branch_labels_unique_per_phase=true`, consistent with D1(1).

**Rule table** (11 rules: 6 branch, 5 deterministic; max LHS 2, max RHS 2; serialized in `tables/E1_ulrf.json`):

| id | LHS | RHS | kind | label |
|---|---|---|---|---|
| B0 | `Q0` | `0 Q0i` | branch | 0 |
| B1 | `Q0` | `1 Q0d` | branch | 1 |
| B2 | `Q0` | `2 Q0z` | branch | 2 |
| B3 | `Q1` | `1 Q1d` | branch | 1 |
| B4 | `Q1` | `2 Q1z` | branch | 2 |
| B5 | `Q2` | `2 Q2` | branch | 2 |
| D1 | `Q0i` | `Q0 A` | deterministic | — |
| D2 | `Q0d A` | `Q1` | deterministic | — |
| D3 | `Q0z $` | `Q2 $` | deterministic | — |
| D4 | `Q1d A` | `Q1` | deterministic | — |
| D5 | `Q1z $` | `Q2 $` | deterministic | — |

**Theorem 4.1 (`E1` branch language and strictness) [D]/[E].**
1. `E1` is an effective BDPT ULRF. At every reachable branch phase the word is `w Q_i A^c $` with the invariant: (i) `w=2^k`, `i=2`, `c=0`; (ii) `w=0^n` (`n≥0`), `i=0`, `c=n`; (iii) `w=0^n 1^m` (`1≤m≤n`), `i=1`, `c=n−m`; (iv) `w=0^n 1^n 2^k` (`n≥1`, `k≥1`), `i=2`, `c=0`. Reading a branch symbol executes the invariant shift; a missing `A` at `Q0d`/`Q1d` (reading 1 with zero counter) or a present `A` at `Q0z`/`Q1z` (reading 2 with nonzero counter) has no applicable deterministic rule and is a dead end.
2. The infinite branch-language is
   `B(E1) = {0^ω} ∪ {0^n 1^n 2^ω : n≥1} = {0^ω} ∪ {0^n1^n 2^ω : n≥0}`;
   every branch is ultimately periodic (hence computable), and all other finite branch words lead to dead ends.
3. `B(E1)` is ω-context-free: `{0^n1^n:n≥0}` is context-free (grammar `S→0S1 | ε`), `{2}` and `{0}` are context-free, and
   `B(E1) = {ε}{0}^ω ∪ {0^n1^n:n≥0}\,{2}^ω`.
4. `B(E1)` is **not** ω-regular. Suppose it were. The ω-language `0^*1^*2^ω` is ω-regular; hence `K=(B(E1)∩0^*1^*2^ω)={0^n1^n2^ω:n≥0}` is ω-regular. For any (nondeterministic) Büchi automaton `A` recognizing `K`, the set `S_A` of states from which `2^ω` has an accepting run is computable from the finite graph, and `{w∈{0,1}^* : w2^ω∈K}` is the set of words labelling finite paths from `A`'s initial state into `S_A`, hence regular. But that set is `{0^n1^n:n≥0}`, not regular (pumping lemma; or Thomas Theorem 1.12/standard). Contradiction.
5. Hence `E1 ∈ ULRF_CF \ ULRF_FC`: it lies in `ULRF_CF` by (3) and is not in W7-A's finite-control class because its branch language is not ω-regular. `E1` has all infinite branches computable, so it satisfies neither `GA^{∃∃}` nor `NGA^{∃∃}`; it is a strictness/realizability witness for the boundary class, not a positive witness.

*Proof.* Invariant (1) by induction on branch steps, checking the five deterministic rules; (2) follows: the only infinite-label paths are `0^ω` (stay at `Q0`), `2^ω` (`B2` from seed), and `0^n1^n2^ω` (`B1` after `n` zeros, then `n−1` times `B3`, then `B4`, then `B5` forever); any 1 with zero counter or 2 with positive counter dead-ends, and `Q2` has only label 2. (3) as displayed. (4) the the regular-prefix argument above. (5) from (2)–(4) and the definition of `ULRF_FC`. ∎

**Finite-prefix verification `[E]/[H]`.** The producer `w8b_ulrf.py` serializes the table to `tables/E1_ulrf.json` (SHA-256 `7137b79ddb467e5bc5209c042d1c54aa7b996a79ebc4c24b150d416f1f4cf1c7`) and enumerates the branch tree to branch depth `D=6`: reachable branch-phase records at depths `0..6` have counts `1,2,3,4,5,6,7` and equal the analytic prefix set `Pref(B(E1))` at every depth; there are `12` dead-end branch histories, exactly the analytic minimal-bad branch words with an available label; at depth 6 the 7 records are `0^6`, `2^6`, and five `0^a1^b`/`0^a1^a2^k` records; the type codes `1^{2|w|}0\,\iota(w)` are injective, prefix-free and round-trip; lasso samples `0^ω`, `2^ω`, `0^21^22^ω` simulate to branch phases; the CFG membership pattern `0^n1^n` is checked for `n≤7`. All 7 independent unittest methods pass (the checker re-implements stepping from the JSON and does not import the producer). The producer's `results.json` also records `alphabet_size=13`, `alphabet_unique=true`, `branch_labels_unique_global=false`, `branch_labels_unique_per_phase=true`, consistent with D1(1) and the 13-token alphabet. These are finite diagnostics; claims (2)–(4) are symbolic proofs, not machine-checked.

**Remark 4.2 (what is still not a positive table).** `E1` is a concrete finite local-rule table with explicit seed and machine-checked finite prefixes, but it is a **negative/boundary** instance: its branch language is ω-context-free and all branches are computable. It does **not** close O-W7A-1 and is not evidence of positive-rate generativity over infinite branches. A positive table would require the W7-A `T_c` verifier (a universal-machine simulation of `K_s`) compiled into a finite semi-Thue/CA table with branch rules; W8-B did not construct that table. The `R_c ∉ ω-CFL` corollary shows the positive table's branch language must be non-context-free, so any one-stack/pushdown encoding is provably insufficient.

---

## 5. Exact status of the positive table and ledger

**Positive side (unchanged / narrowed).** W7-A's conditional Theorem 7 (`𝔘_1` with finite table `R_check ∪ R_branch`) remains **[O]**; no explicit universal machine table or `V_1` verifier program was generated or verified in W8-B. W8-B's contribution on this side is negative-but-sharpening: the positive branch space must be non-context-free (Corollary 3.4) and cannot be realized by any BDPT `ULRF_CF` (Theorem 3.2); `C4` shows `GA^{∃∃}` is already achieved in `ULRF_CF` via free bits, so the gap is entirely the conflict-robust universal exclusion of every computable branch. We did not attempt an unbounded search or a universal-table transcription in this timebox.

| Question | W7-A status | W8-B status |
|---|---|---|
| Regular/finite-control branch boundary | B3: `ULRF_FC` fails `∀∞∃`; `∃∃` possible | recovered by Cor. 3.3(a) |
| One-stack / pushdown / ω-CFL branch boundary | `[O]` O-W7A-3 | **Theorem 3.2**: `ULRF_CF` fails `∀∞∃`, `∀max`; includes `ULRF_1C` |
| Master necessary condition for robust positive rate | no computable branch (Prop. 7) | **no ultimately periodic branch** (`ULRF_UP` excluded, Lemma 3.1); no computable branch is stronger but non-context-free boundary needed for CF |
| Chain-selection semantics | literal `Ch` from W5 T15 D1 | **Prop. 2.1**: literal unrestricted `Ch` trivializes `GA/NGA^{∀∞∃}`; use `Ch^gr` |
| Explicit finite ULRF table in the boundary class | `C4` (2 rules, regular) | **`E1`**: 11 rules, ω-CFL non-regular, serialized + finite-prefix verified |
| `R_c` vs ω-CFL | `R_c` nonempty Π⁰₁ class of randoms | **Cor. 3.4**: `R_c` is not ω-context-free |
| Verified positive `GA^{∀∞∃}` ULRF table | `[O]` O-W7A-1 | still `[O]`; positive branch language must be non-context-free |

---

## 6. Primary sources and evidence ledger

**Fetched and read this pass [P].**
1. **W. Thomas, "Automata on Infinite Objects," Chapter 4 in *Handbook of Theoretical Computer Science, Vol. B* (J. van Leeuwen, ed.), Elsevier/MIT Press, 1990, pp. 133–191.** Read §7 "Context-free ω-languages", pp. 161–165 (from the PDF, printed page numbers as extracted). Verified: Definition p. 162 (context-free ω-language by leftmost derivations with a system of variable sets used infinitely often); **Theorem 7.2 (Cohen, Gold [17]) p. 163**: "An ω-language is context-free iff it belongs to the ω-Kleene closure of the class of context-free languages", with the ω-Kleene closure defined on p. 163 as finite unions of sets `U·V^ω` with `U,V` in the class; p. 164: "Cohen and Gold [17] characterize the context-free ω-languages by pushdown automata with a Muller acceptance condition"; Theorem 1.12 p. 8 and Remark 1.17 p. 9 (regular ω-languages are finite unions `U_iV_i^ω` and nonempty ones contain ultimately periodic words, used for the regular inclusion). Used for Theorem 3.2, Cor. 3.3, E1 nonregularity.
2. **M. Droste, S. Dziadek, W. Kuich, "Logic for ω-Pushdown Automata," preprint dated 31 October 2018 (Information and Computation).** Fetched and read §1–§3 (pp. 1–11). Verified: §3 p. 5 states that ω-context-free languages "coincide with the class of languages recognized by general ω-pushdown automata, both for Büchi- and Muller-acceptance condition"; **Corollary 8 p. 11**: equivalence of (i) ωSPDA-recognizable, (ii) accepted by some ω-pushdown automaton, (iii) contained in the ω-Kleene closure of context-free languages, (iv) generated by a Muller-accepting ω-context-free grammar, (v) generated by a Büchi-accepting ω-context-free grammar in 2-Greibach normal form. Used to justify the pushdown/Büchi/Muller formulations of `ULRF_CF` and the one-stack reading.
3. **S. Guha, I. Jecker, K. Lehtinen, M. Zimmermann, "Parikh Automata over Infinite Words," FSTTCS 2022, LIPIcs 250, 40:1–40:20.** Fetched and read pp. 1–14. Verified: p. 11 states "Every nonempty ω-regular and every nonempty ω-context-free language contains an ultimately periodic word, which is a simple consequence of them being of the form ⋃_j L_j(L'_j)^ω", and Corollary 15 (p. 11) draws the consequence; reference [7] is R. S. Cohen and A. Y. Gold, "Theory of ω-languages. I. Characterizations of ω-context-free languages," *J. Comput. Syst. Sci.* 15(2) (1977) 169–184. Used as corroboration of the Cohen–Gold ultimately-periodic corollary (for the general ω-CFL case; the BPA statement itself is not used).
4. **D. Cenzer and J. B. Remmel, *Effectively Closed Sets*, draft 3 May 2017.** Read Corollary 2.2.16 p. 65 ("Any isolated element of a computably bounded Π⁰₁ class is computable") and the surrounding tree/path definitions on pp. 54–57, 81–83. Used only for the remark that finite/isolated branches of the compact branch tree are computable (not load-bearing for Theorem 3.2); the book's "unique infinite branch" examples are over ω-branching trees `N*`, not binary Cantor trees. (A search snippet claiming noncomputable Π⁰₁ singletons in `2^ω` was rejected: every Π⁰₁ class in `2^ω` is the path set of a computable binary tree, and a unique path of a computable binary tree is computable by the finiteness-detection argument.)

**Inherited records cited without re-fetching [P→]/[W].**
- **R. S. Cohen and A. Y. Gold, "Theory of ω-languages I: Characterizations of ω-context-free languages," *JCSS* 15(2) (1977) 169–184** — cited through Thomas [17] and Droste–Dziadek–Kuich/Guha et al. [7]/[9]; not fetched directly.
- **P. Cholak, *Lectures on Effective Randomness*; R. Downey, *Five Lectures on Algorithmic Randomness*** — Schnorr's theorem and `R_c` facts, via W6-B/W7-A ledgers [P→]; used in Corollary 3.4.
- **Internal:** W7-A (`D1–D6`, `B1–B4`, `B6`, `C4`, `Theorem 7`, `O-W7A-1/-3`), W6-D (`D1–D4`, `Theorem 2.1`, `Prop. 2.4`, `Theorem 2.5`, `Prop. 3.4`), W6-B (`§4`, `Theorem 6`), W5 T15 (`D1–D4`, trace/`Ch` definitions), W5 T3 (`D2–D3`, progressive chains) read in this pass in full/relevant parts; W4 T2 material inherited via W7-A/W6-D (`[W]`).

**Search/verification notes.** Search results initially conflicted on whether every nonempty Büchi-PDA/ω-context-free language contains an ultimately periodic word. One snippet even offered `{a^n b^n c^ω}` as a counterexample; that word *is* ultimately periodic (`u=a^nb^n`, `v=c`), and the snippet was rejected. The primary handbook and survey state the Cohen–Gold `U_iV_i^ω` characterization and the ultimately periodic corollary; the Droste–Dziadek–Kuich Corollary 8 confirms the Büchi/Muller/pushdown/Kleene-closure equivalences. No novelty is claimed for Cohen–Gold, the ultimately periodic corollary, or the pushdown characterizations; W8-B's contributions are their application as an exact ULRF one-stack boundary, the `R_c` non-ω-CFL corollary, the chain-selection correction, and the explicit finite `E1` table/lab.

---

## 7. Failures, limits, open problems, validation

### 7.1 What is proved, what is not
**Proved [D]:** Definitions D1–D4 (BDPT, branch tree/language, `ULRF_UP`/`ULRF_CF`/`ULRF_1C`, graded chains); Proposition 2.1 (unrestricted-chain degeneration); Lemma 3.1 (lasso boundary); Theorem 3.2 (context-free/one-stack boundary, incl. `∀max`); Corollaries 3.3–3.4 (`ULRF_FC`/`ULRF_1C`, `R_c ∉ ω-CFL`); Theorem 4.1 (`E1` invariant, branch language, ω-CFL, non-ω-regular, strictness).
**Finite machine checks [E]/[H]:** serialized `E1` table (11 rules, 13 symbols, max LHS/RHS 2, seed); branch-tree BFS to depth 6 (records counts `1,2,3,4,5,6,7`, 12 dead ends, analytic prefix/dead-end equality); type-code injectivity/prefix-freeness; lasso simulation; CFG count checks; 7 independent unittest methods pass; deterministic producer SHA-256.
**Not proved / not verified:** no positive ULRF `GA^{∀∞∃}` table; no universality/simulation claim for any table; no machine-checked Kolmogorov complexity, randomness, or infinite-branch limit; `ULRF_CF` without branch-determinism/phase-termination; the exact class of branch languages realizable by finite BDPT ULRFs; whether two-stack/queue-restricted ULRFs with non-context-free branch languages can achieve robust positive rate (open); the organization criterion.

### 7.2 Residual risks
1. **Positive table remains open (main risk).** W8-B proves an obstruction, not a positive construction. `E1` is a negative/boundary table with all branches computable; do not cite it as positive-rate evidence.
2. **Branch-determinism/phase-termination hypothesis.** Theorem 3.2 is stated for effective BDPT ULRFs with computable `τ`; general ULRFs with branching non-branch rules or divergent deterministic phases are outside the proof. `ULRF_FC` members without phase-termination are not automatically in our `ULRF_CF` formulation.
3. **Graded-chain convention.** The `∀∞∃` boundary theorem uses `Ch^gr`; under the literal unrestricted `Ch` of W5 T15 D1, `GA/NGA^{∀∞∃}` are trivially satisfied by accelerated subsequence chains (Prop. 2.1). This is a definition-level issue in prior notes, not a mathematical error in the graded readings; W8-A/W8-C/synthesis should reconcile it.
4. **Source scope.** Cohen–Gold 1977 was read only through Thomas's handbook statement and Droste–Dziadek–Kuich/Guha et al.; the 1977 paper itself was not fetched. The ultimately periodic corollary is elementary from Theorem 7.2 as read, and corroborated by Guha et al.
5. **Finite lab limits.** Depth-6 branch enumeration and CFG count checks only; no infinite-branch property is machine-checked. The `E1` type-code and lasso checks are finite syntax/simulation diagnostics.
6. **No physical/geometry/agency claim.** Nothing here asserts dimension, curvature, geometry, quantum structure, selection or a biological interpretation; the ULRF is a mathematical carrier.

### 7.3 Open problems
- **(O-W8B-1)** Serialize a positive finite ULRF table (`O-W7A-1`) with a concrete universal machine and `K_s` verifier; the branch language must be non-context-free (Cor. 3.4) and control memory at least beyond pushdown (Thm 3.2).
- **(O-W8B-2)** Characterize a restricted class beyond context-free (e.g. one-queue, two-stack with bounded alternation, or visibly pushdown plus a counter) that still fails, or prove a positive realization with one such resource.
- **(O-W8B-3)** Characterize the ω-languages realizable as branch languages of finite BDPT ULRFs (does every effective closed ω-language with a decidable tree arise? what is the exact finite-rule class?).
- **(O-W8B-4)** Settle the graded vs unrestricted chain semantics across Waves 5–7 and restate W6-D/W7-A `∀∞∃` claims under `Ch^gr` (no prior files edited here).
- **(O-W8B-5)** Structural (non-trace-scalar) organization criterion (W7-F/W6-B); the positive `T_c` witness is still free-noise branching.

### 7.4 Validation, files, commands
**Created files (this lane):**
- `notes/computation_as_spacetime/wave8/W8-B_ulrf_positive_or_obstruction.md` (this note).
- `experiments/computation_as_spacetime/wave8/W8_B_ulrf/w8b_ulrf.py` (deterministic producer; stdlib only).
- `experiments/computation_as_spacetime/wave8/W8_B_ulrf/tables/E1_ulrf.json` (serialized finite `E1` ULRF table + seed + type-map metadata).
- `experiments/computation_as_spacetime/wave8/W8_B_ulrf/results.json` (producer output).
- `experiments/computation_as_spacetime/wave8/W8_B_ulrf/tests/test_w8b_ulrf.py` (independent checker/tests; does not import the producer).
- `experiments/computation_as_spacetime/wave8/W8_B_ulrf/README.md` (lab guide and non-claims).

**Modified prior files:** none by this lane. **No commit; no staged files.**

**Commands run (from the lab directory):**
```bash
cd experiments/computation_as_spacetime/wave8/W8_B_ulrf
python3 w8b_ulrf.py
python3 -m unittest discover -s tests -v
```
Results: producer exit 0, `ALL_CHECKS_PASS: True`, table SHA-256 `7137b79ddb467e5bc5209c042d1c54aa7b996a79ebc4c24b150d416f1f4cf1c7`, results SHA-256 `00d7da68ee60b6afe9f6c6e96a5250ba9baac4f534df7f54f51d907681ca3c95`; 7/7 independent unittests pass.

---

## 8. Manifest

- **Primary question addressed:** W8-B — ULRF positive table or strengthened bounded-resource obstruction. W8-B chose the strengthened-boundary disjunct: exact one-stack/ω-context-free ULRF boundary (`ULRF_CF ⊆ ULRF_UP` fails robust `∀∞∃`/`∀max`), `R_c ∉ ω-CFL`, chain-selection correction, and an explicit finite non-regular ULRF table `E1` with finite-prefix verification.
- **Files:** listed in §7.4. Only new Wave-8 files; prior files untouched; no commit; no staged files.
- **Validation summary:** deterministic stdlib producer + independent unittest checker; 7/7 tests pass; serialized table and results SHA-256 recorded; finite checks only (no `K`, randomness, noncomputability, infinite branch limit, or universality machine-checked).
- **Residual risk summary:** positive ULRF table still open; BDPT/graded-chain hypotheses; Cohen–Gold 1977 read via handbook/survey; finite lab diagnostics; no physical/geometry/agency claim.
