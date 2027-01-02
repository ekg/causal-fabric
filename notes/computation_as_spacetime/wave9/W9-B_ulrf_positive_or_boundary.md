# W9-B — ULRF: a WQO/Petri-net boundary, an explicit finite BDPT table outside ω-CFL, and what a positive table must do

*Wave-9 lane W9-B, research-worker note. Timeboxed cycle. Read `DIRECTION.md`, `notes/computation_as_spacetime/wave9/WAVE9_BRIEF.md`, `notes/computation_as_spacetime/wave8/W8-B_ulrf_positive_or_obstruction.md`, `notes/computation_as_spacetime/wave7/W7-A_ulrf_generativity.md`, `notes/computation_as_spacetime/wave6/W6-D_conflict_generativity.md`, `notes/computation_as_spacetime/wave6/W6-B_cofinal_accumulation.md`, and `notes/computation_as_spacetime/orientation.md` in this pass. Only new Wave-9 files were created by this lane: this note and `experiments/computation_as_spacetime/wave9/W9_B_ulrf/`. No prior file was modified by this lane; no commit; no staged files.*

**Evidence tags.** **[P]** primary source fetched and read in this pass at the cited locators; **[P→]** prior lane's verified primary source cited as such, not re-fetched this pass; **[W8-B]/[W7-A]/[W6-D]/[W6-B]** prior-wave result read in this pass; **[D]** definition, theorem, proof or correction of this note; **[E]/[H]** exact finite computation in the lab / independent test recomputation; **[O]** open. **Scope statement up front:** W9-B takes the second disjunct of the brief (a stronger exact boundary for named finite classes, plus a serialized finite table and exact characterization of what a positive table must do). It does **not** serialize or verify a positive `GA^{∀∞∃}` table (`O-W7A-1` / `O-W8B-1` / `O-W9B-1` remains open). The new finite table `E2` is a **negative/boundary** witness whose branches are all computable; the positive-table discussion is an existence/characterization result plus explicit obligations, not a verified local table.

**Audit-fix note.** This note was corrected in the Wave-9 audit-fixes pass for adversarial findings G1 and G2: the mixed 0-only/3-only `V_i` case in the Theorem 4.2 proof is supplied via `u(0^m3^k)^ω`, the `0^n1^n2^n3^ω` parenthetical was corrected (`3^ω` has infinitely many `3`s; the mixed word has finitely many `0`s and infinitely many `3`s), and the `E2` token wording is corrected to an atomic token list with whole-symbol matching rather than character substrings. See `W9_AUDIT_FIXES.md`.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for *sustained generative* computation—distinctions maintained, transformations continuing, new organization arising and interacting without annihilation—rather than one-shot computation, static persistence, universal simulation of a supplied program, or noise? Wave 7–8 left the uniform finite local-rule (ULRF) positive table for conflict-robust `GA^{∀∞∃}` open, proved that any such table must have a non-context-free branch language and no ultimately periodic branch, and asked what further exact boundary pins the positive table (W8-B `O-W8B-1`/`O-W8B-2`/`O-W8B-3`). W9-B attacks three parts of that residue: (i) a **new exact boundary beyond ω-context-free control** for monotone well-quasi-ordered (WQO) phase dynamics (Petri nets / vector-addition / multiset rewriting, and all bounded-capacity classes as degenerate cases); (ii) an **explicit serialized finite BDPT ULRF `E2`** whose branch language is not ω-context-free, showing that the W8-B non-context-free requirement is realized by a small finite local table (and that the class of finite BDPT branch languages is strictly larger than `ULRF_CF`); (iii) an **exact branch-language characterization** (finite BDPT ULRFs realize exactly decidable trees / Π⁰₁ classes, conditional only on the standard TM→semi-Thue compilation architecture) and a sharp **necessary-property list** for any positive table.
2. **Alternatives and assumptions held open.** Carriers compared: finite semi-Thue BDPT rewriting (W8-B D1); declared commutative/multiset/vector-addition (Petri-net/VASS) BDPT specialization; bounded queue/counter/space machines; one-counter with zero tests; frozen-stack multi-pushdown with bounded context switches; unbounded FIFO queue; 2-tag systems; finite BDPT ULRF with full Turing-like unbounded memory. Semantic carrier: graded canonical progressive chains `Ch^gr` of W8-B D4 (one record-bearing module per branch stage, no stage skipping), **not** the literal unrestricted `Ch` of W5 T15 D1; all `∀∞∃` statements here are under `Ch^gr`. Type map: canonical growing-interface record-prefix tables `v_w` with computable encoding `e`. Assumptions explicitly tracked: computable type map; effective decidable rewriting; finite alphabet/rule table/seed; fixed universal prefix machine `U` only where `K`/`R_c` are invoked; no primitive clock, foliation, metric, dimension, lattice, topology, physical substrate, oracle or stream is installed. A ULRF or VASS is a declared mathematical carrier, not a physical model.
3. **What counts as advance, boundary, or failure.** Advance: an exact boundary theorem excluding a genuinely new named class (WQO-monotone / Petri-net phase dynamics, including unbounded blind multi-counters), or a concrete finite local table that moves the realizability frontier; an exact characterization of the remaining branch-language class and of the structural properties any positive table must have. Boundary: an exact obstruction naming the dropped hypothesis or class, or a precise statement of what remains unverified. Failure: claiming a verified positive `GA^{∀∞∃}` finite table without one; equating a computable tree index or an existence proof with a serialized/verified local table; proving only a trivially bounded capacity corollary already implied by W7-A B1/B3; counting tests/theorems as progress; interpreting `E2` (all branches computable) as positive-rate evidence; implying geometry/quantum/agency.
4. **Avoiding proxy progress.** The load-bearing content is: (i) the **WQO-monotone boundary** (Theorem 2.2), its **Dickson/Petri-net corollary** (Corollary 2.3), and the demonstration that this carrier class has non-context-free finite-return languages (Lemma 2.4); (ii) the **frozen-stack bounded-switch boundary** and the named-class spectrum (bounded capacity vs blind counters vs one-counter vs queue/tag/2-stack); (iii) the **explicit finite table `E2`** with a non-ω-context-free branch language (Theorems 4.1–4.2) and the strict chain `ULRF_FC ⊊ ULRF_CF ⊊ BDPT-ULRF`; (iv) the **branch-language characterization** (Theorem 5.2), the **existence-vs-verified-table distinction** (Corollary 5.3), and the necessary structural list (Propositions 5.4–5.5, §5.6). The lab checks finite prefixes and finite examples only; no infinite-branch, Kolmogorov-complexity, randomness, or context-freeness claim is machine-checked.
5. **Unresolved and redirection.** The positive ULRF table remains open as a *verified serialized table*; W9-B narrows it to an explicit engineering/verification obligation: compile a decidable `T_1` verifier into a finite semi-Thue table (a linear-space verifier suffices) and check finite prefixes against an independent `K_s` reference. Structurally, any positive table must be outside **both** `ULRF_CF` (one-stack/ω-CFL control) **and** WQO-monotone control (VASS/Petri/bounded counters), must have unbounded dead-end height, and must carry a nondegenerate record/type map; it must also survive the organized-generativity critique (free branch noise is not organization; W6-B, W7-F, W8-A, W8-K). The exact class of ω-branch languages of Petri/VASS fabrics and the exact behavior of two-stack/queue models with bounded but non-frozen alternation remain open.

---

## 1. Inherited framework, graded chains, and the classes defined here

### 1.1 BDPT ULRF framework (recalled from W8-B D1)

A **uniform finite local-rule fabric** is `𝔘=(Γ,R,ℬ,s_0,τ)` with finite alphabet `Γ`, finite rule set `R` of bounded LHS/RHS words applied at every site, branch rules `ℬ⊆R`, finite seed `s_0`, type map `τ` (W7-A D1; W8-B D1). An effective ULRF is **branch-deterministic and phase-terminating (BDPT)** if (W8-B D1):

1. `R=ℬ⊔D`; branch rules carry labels in a finite set `Λ`, pairwise distinct **per phase** (not necessarily globally injective);
2. every reachable word is exactly one of: a **deterministic phase** (exactly one one-step rewrite from `D`, no branch rule), a **branch phase** (one or more branch rules applicable, distinct labels, no `D` rule), or a **dead end** (no applicable rule);
3. **phase-termination**: from every reachable branch phase every maximal finite `D`-sequence ends at a branch phase or dead end.

Write `δ(s,λ)` for the partial **phase successor**: at a reachable branch phase `s`, apply the unique branch rule labelled `λ`, then run the deterministic closure until the next branch phase; `δ(s,λ)` is undefined if that run reaches a dead end. With this notation, W8-B's branch tree is the set of finite label words for which all iterated `δ` are defined, and `B(𝔘)` is the closed set of infinite label words all of whose prefixes are in the tree (W8-B D2). An infinite history has infinitely many branch phases (phase-termination prevents an infinite deterministic phase). Let `T_B(𝔘)` be that tree and `Max_∞(𝔘)≠∅ ⇔ B(𝔘)≠∅` (W8-B D2).

**Definition D1 (`BDPT-ULRF`).** The class of finite effective BDPT ULRFs with finite `Γ,R,s_0`, finite label set `Λ`, computable type map `τ`, and canonical growing-interface record-prefix types `τ(w)=v_w` (where `w` is the record of branch labels, one symbol appended per branch step). Write `ULRF_FC`, `ULRF_CF`, `ULRF_1C`, `ULRF_UP` for W8-B D3's finite-control/regular, ω-context-free, one-counter, and ultimately-periodic-branch subclasses, and `ULRF_UNB` for unbounded effective fabrics (W7-A D5).

### 1.2 Semantics: graded chains `Ch^gr`

We adopt `Ch^gr` of W8-B D4: at branch stage `n`, the canonical module `A_n(h)` is the causal past of the `n`-th branch event together with the canonical `n`-entry record table `v_{w_n}`; a graded chain has `τ(B_n)` of arity exactly `n` (no stage skipping). W8-B Proposition 2.1 is inherited without change: under the literal unrestricted subsequence reading of W5 T15 D1, every effective ULRF with unbounded distinct type arities admits noncomputable accelerated chains satisfying both `GA^{∀∞∃}` and `NGA^{∀∞∃}` trivially, so the conflict-robust predicates would collapse. Every `∀∞∃`/`∀max` assertion in this note is under `Ch^gr`; the graded vs unrestricted reconciliation across Waves 5–7 remains `O-W8B-4`. The innovation rate is `ι(p)=liminf_n K(T_n)/n` with `T_n=e(v_{w_1})#…#e(v_{w_n})` for a fixed universal prefix machine `U` and computable encoding `e` (W8-B D4; W7-A D3).

### 1.3 Named classes defined in W9-B

**Definition D2 (WQO-monotone BDPT ULRF).** A BDPT ULRF `𝔘` is **WQO-monotone** if there exist a set `S` with a well-quasi-order `≤` (every infinite `x_0,x_1,…∈S` has `i<j` with `x_i≤x_j`) and a map `φ` from reachable branch-phase words to `S` such that **(M)**:

> for all reachable branch phases `s,t` and all labels `λ`, if `φ(s)≤φ(t)` and `δ(s,λ)` is defined, then `δ(t,λ)` is defined and `φ(δ(s,λ))≤φ(δ(t,λ))`.

Neither `φ` nor `≤` is required to be computable; only `𝔘`'s step relation is. (M) is a semantic sufficient condition; the theorem below uses only its classical consequence.

**Definition D3 (commutative / vector-addition / Petri-net fabrics).** A **multiset rewriting fabric** `MR(P,R,m_0)` has finite place set `P`, seed `m_0∈N^P`, finite rules `r=(u_r,v_r)` with `u_r,v_r∈N^P` (rule enabled at `m` iff `m≥u_r`, firing `m↦m−u_r+v_r`), and labels (take labels to be rule ids so per-phase labels are distinct). Its histories are finite firing sequences; a branch phase is every marking. A **vector-addition system with states (VASS)** `(Q,P,T,(q_0,m_0))` has finite control `Q`, transitions `t=(q,u,q',v)` enabled at `(q,m)` iff `m≥u`, firing `(q,m)↦(q',m−u+v)`. `ULRF_PN` denotes the declared class of these fabrics (branch-only Petri/VASS phase dynamics). `ULRF_kVA` is the `k`-counter blind nonnegative subclass (`Q` finite, `k` counters, no zero tests).

*Encoding remark 1.1.* A finite `MR`/VASS fabric can be block-encoded as a finite BDPT semi-Thue ULRF: write `(q,m)` as `| q # p_1^{m_1} # … # p_P^{m_P} $`; one branch rule per transition hands control to a deterministic scanner that removes the fixed finite multiset `u_t` from the relevant blocks and inserts the fixed finite multiset `v_t`, then returns to the branch phase. Because each scanner is a fixed finite schedule over finitely many blocks, the resulting table is finite and phase-terminating. This encoding lemma is routine and **not serialized/machine-checked here**; the W9-B lab serializes the marking-level VASS `VASS_example.json`, not its block-encoded semi-Thue image. Thus Corollary 2.3 is exact for the declared `ULRF_PN` class and applies to finite BDPT semi-Thue realizations modulo this routine encoding.

**Definition D4 (bounded-resource and multi-stack/queue/tag classes).**
- `ULRF_BQ(B)`: finite control + FIFO queue over finite alphabet with length `≤B` at every reachable configuration.
- `ULRF_BC(B)`: finite control + counter(s) with value in `{0,…,B}`.
- `ULRF_BS(B)`: reachable configuration word length `≤B` (W7-A `ULRF_BV(B)`).
- `ULRF_1C`: one unbounded counter with zero tests (a pushdown automaton with one stack symbol; W8-B `ULRF_1C`).
- `ULRF_2S_frozen(K)`: `k` stacks, finite control, at most `K` context switches; in each phase exactly one stack is active (only it is pushed/popped), and whenever the machine switches to a stack, its previous content is never read again (equivalently every new context starts with an empty active stack).
- `ULRF_Q`: one unbounded FIFO queue with finite control (unrestricted).
- `ULRF_TAG`: tag-system rewriting (global deletion of the first `m` symbols, append a word depending on the first symbol).

No global clock, no synchronous CA is needed for any theorem here; a synchronous finite CA with finite seed is a special case of a finite local table and is covered by the same arguments where it is a BDPT ULRF.

---

## 2. The WQO-monotone boundary: Dickson / Petri nets beyond ω-CFL

### 2.1 Dickson's lemma for `N^P`

**Lemma 2.1 (Dickson) [D], standard.** For every finite `P` and every infinite sequence `m_0,m_1,…∈N^P`, there exist `i<j` with `m_i≤m_j` componentwise.

*Proof.* Induction on `|P|`. `|P|=1`: an infinite sequence in `N` has an infinite nondecreasing subsequence (if some value occurs infinitely often, take it; otherwise take successive record maxima). For `|P|=d+1`, write `m_k=(a_k,b_k)` with `a_k∈N^d`, `b_k∈N`. By induction choose an infinite subsequence `k_0<k_1<…` with `a_{k_0}≤a_{k_1}≤…`; then apply the `d=1` case to the infinite sequence `(b_{k_l})_l` to obtain `l<l'` with `b_{k_l}≤b_{k_{l'}}`. Then `m_{k_l}≤m_{k_{l'}}`. ∎

Primary confirmation: Blondin–Finkel–Goubault-Larrecq (LMCS 2020) §2 p. 4 state the wqo definition ("for every infinite sequence `x_0,x_1,…∈X`, there exist `i<j` such that `x_i≤x_j`") and "`N^d` is well-quasi-ordered by `≤` where `x≤y` iff `x(i)≤y(i)` for every `i∈[d]`" **[P]**; the sequence form also appears as Dickson's lemma in standard Petri-net notes (e.g., TUM Petri-net notes Lemma 3.2.2 p. 85, search-verified lead) **[S]**.

### 2.2 The WQO-monotone boundary theorem

**Theorem 2.2 (WQO-monotone BDPT boundary) [D].** Let `𝔘∈BDPT-ULRF` be WQO-monotone (D2) with computable type map and graded chains `Ch^gr`. Then either `Max_∞(𝔘)=∅`, or `B(𝔘)` contains an ultimately periodic word `uv^ω` (`u,v∈Λ^*`, `v≠ε`) whose unique infinite history is computable and whose graded canonical trace is computable. Consequently, if `Max_∞(𝔘)≠∅` (so `B(𝔘)≠∅`), then along that history `ι=0` and `Comp(t)` holds, so
`¬GA^{∀∞∃}(𝔘)`, `¬NGA^{∀∞∃}(𝔘)`, `¬GA^{∀max}(𝔘)`, `¬NGA^{∀max}(𝔘)`.

*Proof.* Assume `Max_∞(𝔘)≠∅`; choose an infinite history `h`. It has infinitely many branch phases `s_0,s_1,s_2,…` (after a finite deterministic prefix; if the history starts with deterministic steps we take `s_0` to be the first branch phase encountered, and the finite prefix is computable) with labels `λ_1,λ_2,…` and `δ(s_{k-1},λ_k)=s_k`. By (M) the values `φ(s_0),φ(s_1),…∈S` form an infinite sequence in a wqo, so choose `i<j` with `φ(s_i)≤φ(s_j)`.

Let `β=λ_{i+1}…λ_j` be the nonempty finite block of labels between `i` and `j`. We claim that `β` is simulable from `s_j` and returns to a phase `t` with `φ(t)≥φ(s_j)≥φ(s_i)`. Define `t_0=s_j`; inductively for `k=0,…,j-i-1`, assume `φ(s_{i+k})≤φ(t_k)`; since `δ(s_{i+k},λ_{i+k+1})=s_{i+k+1}` is defined, (M) gives `δ(t_k,λ_{i+k+1})` defined and `φ(t_{k+1})≥φ(s_{i+k+1})`, where `t_{k+1}=δ(t_k,λ_{i+k+1})`. At `k=j-i` we have `φ(t_{j-i})≥φ(s_j)≥φ(s_i)`; the hypothesis of the induction is restored, so the block `β` can be replayed forever. Hence every finite prefix of the label word `p:=λ_1…λ_i β^ω` is in `T_B(𝔘)` (all iterated `δ` defined, never dead-ending), and therefore `p∈B(𝔘)` by W8-B D2.

By BDPT branch-determinism and phase-termination, `p` determines a unique infinite history: simulate the finite prefix `λ_1…λ_i`, then repeat the finite block `β`; at each branch phase the label `λ` determines the unique applicable branch rule, and the deterministic closure terminates effectively, so the sequence of words, rule choices and phase-successors is total computable from the finite data `(i,β)` and the finite table of `𝔘`. Apply the computable type map and encoding `e` stage by stage: the graded trace `t(h)` is a total computable sequence of type codes. A universal machine with a program containing `𝔘`, `i`, `β` and a self-delimiting code of `n` prints `T_n`, so `K(T_n)≤L+K(n)+O(1)≤L+2\log n+O(1)`, hence `ι=0`; and `t(h)` is effectively presented, so `Comp(t)` holds and `NGA` is false on this chain. Therefore the conflict-robust predicates fail at `h` (non-vacuity holds because `Max_∞≠∅`); `∀max` fails at the infinite maximal history `h`. ∎

**Remark 2.2a (not a periodic-state claim).** Theorem 2.2 asserts the existence of an ultimately periodic *transition/label history*, not that markings or states repeat; in Petri nets the repeated block can strictly increase the marking. This is exactly the distinction noted in the WSTS literature: wqo plus monotonicity gives a pumpable self-covering segment, not necessarily a periodic *execution*; for firing *words*, repeating the segment yields `u v^ω`. The standard Petri-net monotonicity lemma (`M→^t M'` and `M̃≥M ⇒ M̃→^t M̃'` with `M̃'≥M'`) is stated in Meyer–Muskalla–Saivasan, *Concurrency theory*, Lemma 3.2 p. 22 **[P]**, and Blondin–Finkel–Goubault-Larrecq LMCS 2020 p. 5 states that Petri nets are deterministic and have strong-strict monotonicity **[P]**.

### 2.3 Corollary: Petri / VASS / blind multi-counter fabrics fail

**Corollary 2.3 (Petri/VASS/multiset boundary) [D].**
1. Every `MR(P,R,m_0)∈ULRF_PN` (branch-only multiset rewriting with finite places, rule labels = rule ids) is WQO-monotone: take `S=N^P`, `φ=id`, `≤` componentwise (a wqo by Lemma 2.1). Rule `r` is enabled at `m` iff `m≥u_r`; if `m≤m'` then `m'≥u_r` and `m−u_r+v_r≤m'−u_r+v_r`, so (M) holds. Hence if `MR` has an infinite firing sequence it has a computable ultimately periodic one (repeat the block between a Dickson pair), with computable graded trace and `ι=0`; all four robust predicates fail.
2. Every VASS `(Q,P,T,(q_0,m_0))` is WQO-monotone: take `S=Q×N^P` with `(q,m)≤(q',m') :⇔ q=q' and m≤m'` (a finite disjoint union of wqos, hence a wqo), `φ=id`; if `(q,m)≤(q,m')` and transition `(q,u,q',v)` is enabled at `(q,m)`, then it is enabled at `(q,m')` and `(q',m−u+v)≤(q',m'−u+v)`. Hence all four robust predicates fail whenever the infinite-run set is nonempty.
3. Every `ULRF_kVA` (finite control plus `k` nonnegative blind counters, no zero tests) is a VASS and fails the same way. Every fixed-capacity counter/queue/space machine (`ULRF_BQ(B)`, `ULRF_BC(B)`, `ULRF_BS(B)`) is also WQO-monotone (finite state, `S` finite, `≤` equality on states; transitions are deterministic per label in a BDPT fabric), and in any case is covered by W7-A B1/B3 (Proposition 3.1 below).
4. By Encoding Remark 1.1 the same boundary applies to finite BDPT semi-Thue ULRFs realizing `MR`/VASS fabrics, modulo the routine block encoding (not machine-checked).

*Proof.* (1)–(3) are immediate from D2/D3 and Theorem 2.2; (4) is the encoding remark. ∎

**Why this is not subsumed by W8-B Theorem 3.2.** The ω-CFL boundary is a statement about the *branch language* (a finite union of `U_iV_i^ω` with CFL `U_i,V_i`, hence containing an ultimately periodic word). The WQO boundary is a statement about the *phase state space and its monotonicity*, not about context-freeness of the branch language. Its carrier class is genuinely different: `ULRF_PN` can have a **non-context-free language of complete return histories** (Lemma 2.4), and it involves no pushdown stack at all. We do not claim that every ω-branch language of a VASS is non-ω-CFL (that question is left open); the value of Corollary 2.3 is that it excludes unbounded multi-place Petri/multiset dynamics independently of Cohen–Gold, and that a positive ULRF table must fail *both* mechanisms.

### 2.4 Petri/VASS finite-return language can be non-context-free

**Lemma 2.4 (a VASS with non-CFL complete-return language) [D].** Let `V_1` have places `q,A,B`, initial marking `(1,0,0)`, and transitions
`a: (1,0,0)→(1,1,0)` (adds `A`), `b: (1,1,0)→(1,0,1)` (`A` to `B`), `c: (1,0,1)→(1,0,0)` (removes `B`), all with label equal to their name. Let `Ret(V_1)` be the set of words over `{a,b,c}` whose firing returns to `(1,0,0)`.
1. `w∈Ret(V_1)` iff every prefix of `w` satisfies `#a≥#b≥#c`, and `#a=#b=#c` at the end.
2. `Ret(V_1) ∩ a^*b^*c^* = {a^n b^n c^n : n≥0}`, which is not context-free; so `Ret(V_1)` is not context-free.
3. Consequently the class `ULRF_PN` is not a context-free rewriting class; W8-B's ONE-STACK/ω-CFL boundary does not describe it.

*Proof.* (1) The control place `q` always holds one token; after any prefix the marking is `(1,#a−#b,#b−#c)`. All transitions require `q≥1`; `b` is enabled iff `#a−#b≥1` (i.e. `#a≥#b` before the step, `#a≥#b` after), `c` iff `#b−#c≥1`; hence the prefix inequalities; return to `(1,0,0)` iff `#a=#b=#c`. (2) In `a^p b^q c^r`, prefix validity is `q≤p` and `r≤q`, and return is `p=q=r`; hence exactly `a^n b^n c^n`. This language is not context-free: if it had a CFG with pumping length `p`, consider `w=0^p1^p2^p` (renaming `a,b,c` to `0,1,2`); any pumping decomposition `w=uvxyz` with `|vxy|≤p`, `|vy|≥1` has `vxy` meeting at most two adjacent blocks (otherwise it would contain all `p` symbols of the middle block plus at least two others, length `≥p+2>p`). Pumping changes the counts in at most two blocks while leaving a third unchanged; equality of all three counts in `uv^ixy^iz` for all `i` forces all count increments to be zero, contradicting `|vy|≥1`. (3) Immediate from (2). ∎

The lab serializes `V_1` as `tables/VASS_example.json` and verifies finitely: `1320` monotonicity checks on `{0..3}^3`, valid firing prefixes `∏_{k=1}^{10} a^k b^k c^k` returning to `(1,0,0)` at every block boundary, Dickson pair `(0,1)` and replay of the block `abc` for 50 periods, and finite windows of the complete-return language (`total_returning_words = 1, 5, 42` for length `3,6,9`; ordered `a^*b^*c^*` returns exactly one per length) **[E]/[H]**.

---

## 3. Named bounded-resource, queue, tag, and frozen-stack classes

**Proposition 3.1 (bounded capacity collapse) [D/W7-A].** Every `ULRF_BQ(B)`, `ULRF_BC(B)`, `ULRF_BS(B)` is finite-state: there are finitely many reachable configurations (bounded by `|Q|·∑_{i≤B}|Γ|^i` for a queue, `|Q|·(B+1)` for one bounded counter, `∑_{i≤B}q^i` for bounded word length). Hence any nonempty infinite-history set contains an eventually periodic rule/label history (repeat a cycle of the finite transition graph); with computable `τ` it has `ι=0` and computable graded trace, so `GA^{∀∞∃}`, `NGA^{∀∞∃}`, `GA^{∀max}`, `NGA^{∀max}` fail. This is the named-queue/counter/space specialization of W7-A B1/B3 (`ULRF_BV(B)`).

**Proposition 3.2 (unbounded counters: zero tests vs blind) [D/W8-B].**
- A one-counter machine with zero tests is a pushdown automaton with one stack symbol; its Büchi/Muller ω-language is an ω-CFL (Droste–Dziadek–Kuich Corollary 8 p. 11 **[P]**; W8-B D3). Hence a BDPT `ULRF_1C` fabric's branch language is ω-CFL and W8-B Theorem 3.2 applies: it fails `GA/NGA^{∀∞∃}`, `GA/NGA^{∀max}` (W8-B Corollary 3.3(b)).
- An unbounded blind nonnegative multi-counter fabric is `ULRF_kVA` and fails by Corollary 2.3, even with arbitrary finite control and many places.
- Thus the boundary separates "zero-test/pushdown" power (killed by ω-CFL periodicity) from "monotone blind counters" power (killed by Dickson); combining them (e.g., two zero-tested counters, two stacks, or a queue) leaves the excluded classes.

**Proposition 3.3 (frozen-stack bounded context switches are ω-CFL) [D].** Consider a BDPT branch machine with finitely many stacks, at most `K` context switches, where in each context exactly one stack is active and a switch starts a new context with empty active stack (old stack contents never read again; `ULRF_2S_frozen(K)`). Then the ω-language of infinite branch-label runs is accepted by a Büchi pushdown automaton: simulate the machine with a single stack; at the start of each context push a fresh bottom marker `⊥_i` and never pop below it, so old abandoned content is irrelevant; the finite control records the current context and phase. Acceptance (Büchi) depends on the finite control of the simulation. By Droste–Dziadek–Kuich Corollary 8 p. 11 **[P]** (Büchi pushdown ≡ ω-context-free), the branch language is ω-CFL; then W8-B Theorem 3.2 gives a computable ultimately periodic branch and failure of all four robust predicates whenever `Max_∞≠∅`. (If a model allows returning to an old stack with its content, or transferring symbols between stacks within a bounded number of switches, this single-stack simulation fails; such models are not covered here.)

**Proposition 3.4 (unbounded universal carriers: no impossibility claimed) [P/P→].**
- A finite-control machine with one unbounded FIFO queue is Turing-equivalent: Bravetti–Carbone–Zavattaro, *On the Boundary between Decidability and Undecidability of Asynchronous Session Subtyping*, Definition 4.1 p. 30 and p. 30 "Queue machines are Turing-equivalent [15]", Theorem 4.2 p. 35 (single consuming queue machines are Turing-complete) **[P]**.
- Unbounded 2-tag systems are universal (Cook 2004, pp. 4–8, via W7-A/W8-B ledger **[P→]**); a tag system with bounded word length is finite-state (Proposition 3.1).
- Two unrestricted stacks with transfer between them are outside the frozen-stack model; no theorem here excludes them.
Therefore no theorem in W9-B excludes `ULRF_Q`, `ULRF_TAG` (unbounded) or unrestricted two-stack fabrics; they are the kinds of resources a positive table may need.

**Summary table (named classes).**

| Class | Memory/mechanism | Boundary result | Robust `GA^{∀∞∃}` |
|---|---|---|---|
| `ULRF_FC` (regular branch) | finite control | W7-A B3; W8-B Cor 3.3(a) | fails |
| `ULRF_UP` (periodic branch) | any with periodic branch | W8-B Lemma 3.1 | fails |
| `ULRF_CF`, `ULRF_1C`, one-stack | pushdown / zero test | W8-B Thm 3.2, Cor 3.3(b) | fails |
| `ULRF_2S_frozen(K)` | ≤K frozen-stack contexts | Proposition 3.3 + W8-B Thm 3.2 | fails |
| `ULRF_BQ(B)`, `ULRF_BC(B)`, `ULRF_BS(B)` | fixed capacity `B` | Proposition 3.1 / W7-A B1,B3 | fails |
| `ULRF_kVA`, `MR(P,R)` (Petri) | monotone blind counters | Corollary 2.3 / Thm 2.2 (Dickson) | fails |
| `ULRF_Q`, unbounded 2-tag | unbounded queue / tag | Turing-equivalent (**[P]** / **[P→]**) | **not excluded** |
| `ULRF_UNB` (Turing-like) | unbounded local rules/memory | no impossibility in W7-A/W8-B/W9-B | **open/possible** |

**Remark 3.5 (linear-space verifiers are not excluded).** The positive architecture's verifier for `T_1` (W7-A §5.1) needs only linear working space: on input `σ` of length `n`, loop over `n'≤n`, `s≤n`, and descriptions `d` of length `<n'−1≤n`; simulate the fixed universal machine `U` for `s` steps (storing `d`, the simulation tape of `O(n)` cells, and `O(log n)` counters), compare the output with `σ↾n'`, and reuse the space for each `d`. Hence `T_1∈DSPACE(n)`. Therefore no "bounded-space" boundary can be pushed to linear space; only fixed-capacity space (Proposition 3.1) is finite-state, while a linear-space verifier can encode a universal test (and by Theorem 5.2 a finite semi-Thue implementation exists in principle).

---

## 4. Explicit finite BDPT ULRF `E2` with a non-ω-context-free branch language

### 4.1 Table

**Alphabet** (15 atomic tokens): `Γ={0,1,2,3,|,A,B,$,Q0,Q1,Q2,Q3,Q0i,Q1d,Q1e}`. Here `|` and `$` are separator/end tokens, `A,B` are unary counter symbols, `Q0..Q3` are branch-phase tokens, and `Q0i,Q1d,Q1e` are deterministic moving-head tokens. All tokens are atomic symbols of a **token list**; rewriting matches whole tokens and does not decompose token names into characters, so prefix/substring relations among the literal token labels (e.g. `Q0` vs `Q0i`, `Q1` vs `Q1d`/`Q1e`) are immaterial. **Seed:** `| Q0 $`.

**Record alphabet** `{0,1,2,3}`; record at a branch phase is the token prefix before `|`. **Type code:** `e(v_w)=1^{2|w|}0\,\iota(w)` with `0↦00, 1↦01, 2↦10, 3↦11` (length `4|w|+1`).

**Rules** (15: 8 branch, 7 deterministic; serialized in `tables/E2_ulrf.json`, SHA-256 `c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`):

| id | LHS | RHS | kind | label |
|---|---|---|---|---|
| B0 | `| Q0` | `0 | Q0i` | branch | 0 |
| B1 | `| Q0 A` | `1 | Q1d` | branch | 1 |
| B2 | `| Q0 $` | `3 | Q3 $` | branch | 3 |
| B3 | `| Q1 A` | `1 | Q1d` | branch | 1 |
| B4 | `| Q1 B` | `2 | Q2` | branch | 2 |
| B5 | `| Q2 B` | `2 | Q2` | branch | 2 |
| B6 | `| Q2 $` | `3 | Q3 $` | branch | 3 |
| B7 | `| Q3` | `3 | Q3` | branch | 3 |
| D1 | `Q0i` | `Q0 A` | deterministic | — |
| D2 | `Q1d A` | `A Q1d` | deterministic | — |
| D3 | `Q1d B` | `B Q1d` | deterministic | — |
| D4 | `Q1d $` | `B Q1e $` | deterministic | — |
| D5 | `A Q1e` | `Q1e A` | deterministic | — |
| D6 | `B Q1e` | `Q1e B` | deterministic | — |
| D7 | `| Q1e` | `| Q1` | deterministic | — |

Max LHS length 3, max RHS length 4; labels are unique per phase (`branch_labels_unique_global=false`, `branch_labels_unique_per_phase=true`: labels 1,2,3 recur across different phases).

### 4.2 Theorem 4.1 (E2 invariants, BDPT, branch language) [D]/[E]

**Theorem 4.1.** `E2` is an effective BDPT ULRF over 15 symbols with 15 rules and seed `| Q0 $`. Its reachable branch phases and deterministic phases satisfy:
1. *Branch-phase invariants* (exactly one `|` and one `$`; all words have the form below):
   - `Q0`: `0^n | Q0 A^n $`, `n≥0`;
   - `Q1`: `0^n 1^m | Q1 A^{n−m} B^m $`, `n≥1`, `1≤m≤n`;
   - `Q2`: `0^n 1^n 2^k | Q2 B^{n−k} $`, `n≥1`, `1≤k≤n`;
   - `Q3`: `0^n 1^n 2^n 3^k | Q3 $` (`n≥1,k≥1`) or `3^k | Q3 $` (`n=0,k≥1`).
2. *Deterministic phases*: from each branch rule application, the deterministic closure terminates after at most `2|w|+3` steps (linear in the current word length) at the next branch phase. There are no reachable dead ends; every reachable word is uniquely classifiable as a branch phase or a deterministic phase; at every branch phase the applicable branch rules have pairwise distinct labels.
3. *Branch language*:
   \[
     B(E2)=\{0^\omega\}\ \cup\ \{3^\omega\}\ \cup\ \{0^n1^n2^n3^\omega : n\ge1\}.
   \]
   Every branch is ultimately periodic and computable.
4. `E2` satisfies none of `GA^{∃∃}`, `NGA^{∃∃}`, `GA^{∀∞∃}`, `NGA^{∀∞∃}`, `GA^{∀max}`, `NGA^{∀max}` (all its infinite branches are computable; `Max_fin=∅`, `Max_∞≠∅`).

*Proof.* (1)–(2) by induction on branch steps, checking the rule table. Start at seed `| Q0 $`, the `Q0` invariant with `n=0`. From `0^n | Q0 A^n $`:
- B0 gives `0^n0 | Q0i A^n $`, D1 gives `0^{n+1}| Q0 A^{n+1}$` (again `Q0`);
- if `n≥1`, B1 gives `0^n1 | Q1d A^{n−1}$`; the head `Q1d` moves right across `A`s (D2) and across any `B`s (D3) to reach `Q1d $`; D4 inserts `B` and sets `Q1e`; `Q1e` moves left across `B`s (D6) and `A`s (D5) to `| Q1e`; D7 restores `| Q1`, yielding `0^n1 | Q1 A^{n−1}B$` (`Q1` invariant with `m=1`);
- if `n=0`, B2 gives `3|Q3$`.
From `0^n1^m | Q1 A^{n−m}B^m $`:
- if `n−m≥1`, B3 gives `0^n1^{m+1}|Q1d A^{n−m−1}B^m$`; the same head sweep D2/D3 (right), D4 (insert `B`), D6/D5 (left), D7 yields `0^n1^{m+1}|Q1 A^{n−m−1}B^{m+1}$`;
- if `n−m=0` (so `m≥1`), B4 gives `0^n1^n2|Q2 B^{n−1}$`.
From `0^n1^n2^k | Q2 B^{n−k}$` (`1≤k≤n`):
- if `n−k≥1`, B5 gives `0^n1^n2^{k+1}|Q2 B^{n−k−1}$`;
- if `n−k=0`, B6 gives `0^n1^n2^n3|Q3$`.
From `Q3` words, B7 loops `3|Q3→33|Q3`. At each branch phase the listed branch LHSs are the only applicable branch rules and have distinct labels: at `Q0` with `n≥1` both B0 (`|Q0`, label 0) and B1 (`|Q0 A`, label 1) apply (distinct labels); at `Q0` with `n=0`, B0 and B2 (labels 0 and 3); at `Q1` exactly one of B3 (if `n−m≥1`) or B4 (if `n−m=0`); at `Q2` exactly one of B5/B6; at `Q3` only B7. During deterministic phases the unique head token (`Q1d`/`Q1e`) makes exactly one deterministic rule applicable, and no branch LHS (`| Q0` etc.) is present; the sweep length is at most `2n+3`. Thus BDPT conditions hold and no dead ends are reachable (every branch phase has at least one branch rule; deterministic closures always reach a branch phase). (3) An infinite history from `Q0` either takes B0 forever (`0^ω`), or takes B0 finitely many times to reach `n≥1` and then must take B1 once (the only non-0 continuation), then at `Q1` must take B3 `n−1` more times (B4 is not applicable while `A` is present) to reach `0^n1^n | Q1 B^n`, then B4 once and B5 `n−1` times, then B6 once, then B7 forever: `0^n1^n2^n3^ω`. From the seed, B2 gives `3^ω`. There are no other infinite branches because dead ends do not exist and each phase's available labels are as listed. (4) All branches in (3) are ultimately periodic hence computable; the graded canonical trace along a computable history is computable (`K(T_n)≤L+O(\log n)`), so `ι=0` and `Comp` holds on every branch; therefore none of the existential or robust predicates hold. ∎

### 4.3 Theorem 4.2 (`B(E2)` is not ω-context-free) [D]

**Theorem 4.2.** The closed ω-language `B(E2)` is not ω-context-free (Cohen–Gold), hence `E2∈BDPT-ULRF∖ULRF_CF`. It is also not ω-regular: if it were, then `B(E2)∩0^*1^*2^*3^ω = {3^ω}∪{0^n1^n2^n3^ω:n≥1}` would be ω-regular, and the standard Büchi-automaton prefix argument (as in W8-B Theorem 4.1(4)) would make `{w∈{0,1,2}^*:w3^ω∈B(E2)}={0^n1^n2^n:n≥0}` regular, contradicting the pumping lemma (cf. Lemma 2.4(2)).

*Proof.* Suppose for contradiction that `B:=B(E2)=⋃_{i=1}^k U_iV_i^\omega` with `U_i,V_i⊆{0,1,2,3}^*` context-free (Cohen–Gold characterization; W8-B D3/Theorem 3.2 with Thomas §7 Theorem 7.2 p. 163 **[P→]**; Guha–Jecker–Lehtinen–Zimmermann, *Parikh Automata over Infinite Words*, p. 11 **[P]**; Droste–Dziadek–Kuich Corollary 8 p. 11 **[P]**). Discard terms with `U_i=∅` or `V_i={ε}` (they contribute no infinite words). For any remaining term and any `u∈U_i` and nonempty `v∈V_i`, the periodic word `u v^ω` belongs to `U_iV_i^ω⊆B`.

- If some nonempty `v∈V_i` contains a symbol from `{1,2}`, then `v^ω` has infinitely many `1`s or `2`s, and `u v^ω` is not in `B` (every word of `B` has only finitely many `1`s and `2`s). Contradiction.
- If some nonempty `v∈V_i` contains both `0` and `3`, then `v^ω` has infinitely many `0`s and infinitely many `3`s; no word of `B` has infinitely many of both (`0^ω` has no `3`s, `3^ω` has no `0`s, and `0^n1^n2^n3^ω` has finitely many `0`s and infinitely many `3`s). Contradiction.
- If `V_i` contains both a nonempty 0-only word `0^m` and a nonempty 3-only word `3^k`, then for any `u∈U_i` the infinite concatenation `u(0^m3^k)^ω ∈ U_i V_i^ω` has infinitely many `0`s and infinitely many `3`s, again contradicting the characterization of `B`. (This is the mixed 0-only/3-only case: no single `v∈V_i` need contain both symbols, yet the term `U_i V_i^ω` still produces a forbidden periodic word.)
- Hence for each remaining term, `V_i∖{ε}⊆0^+` or `V_i∖{ε}⊆3^+`.
  - If `V_i∖{ε}⊆0^+`: then for every `u∈U_i`, `u0^ω∈B`; the only word of `B` with infinitely many `0`s is `0^ω`, so `u∈0^*` and the term contributes only `0^ω`.
  - Thus `B={0^ω}∪⋃_{i∈I}U_i3^ω` where `I` indexes the terms with `V_i∖{ε}⊆3^+` (including terms covering `3^ω`; note `0^ω` is already covered).

Now consider `Pre(B):={x∈{0,1,2}^* : x3^ω∈B}`. By the display, `x∈Pre(B)` iff `x=0^n1^n2^n` for some `n≥0`: precisely `{0^n1^n2^n:n≥0}`. On the other hand, for `x∈{0,1,2}^*`, `x3^ω∈U_iV_i^ω` (with `V_i⊆{ε}∪3^+`) iff there is `r≥0` with `x3^r∈U_i`: indeed `x3^ω=u v_1v_2…` forces all nonempty `v_j` to be powers of `3` and `u=x3^r`; conversely if `x3^r∈U_i` and `V_i` contains a nonempty `3^m`, then `x3^ω=x3^r(3^m)^ω∈U_iV_i^ω⊆B`. Hence
\[
\{0^n1^n2^n:n\ge0\}=\bigcup_{i\in I}\ (U_i\cap\{0,1,2\}^*3^*)\,/\,3^*,
\]
the right quotient by `3^*`. Each `U_i∩{0,1,2}^*3^*` is context-free (CFL closed under intersection with regular languages); the right quotient of a CFL by `3^*` is context-free (a PDA for `U_i` can be simulated on `x` and then, in a nondeterministic tail mode, fed `k≥0` copies of `3` without consuming input; accept iff the simulated PDA accepts). A finite union of CFLs is context-free, so `{0^n1^n2^n:n≥0}` would be context-free, contradicting the pumping-lemma argument in Lemma 2.4(2). ∎

### 4.4 Strict chain of finite-table classes

**Corollary 4.3 [D]/[E].** Let `BDPT-ULRF` be the class of finite branch-deterministic phase-terminating semi-Thue ULRFs with finite label/record alphabet and computable type map. Then
\[
  \text{ULRF\_FC}\ \subsetneq\ \text{ULRF\_CF}\ \subsetneq\ \text{BDPT-ULRF}.
\]
- `C4` (W7-A §4; 2 rules) is in `ULRF_FC` (`B(C4)={0,1}^ω`).
- `E1` (W8-B Thm 4.1; 11 rules) is in `ULRF_CF∖ULRF_FC` (`B(E1)={0^ω}∪{0^n1^n2^ω}` is ω-CFL but not ω-regular).
- `E2` (Theorems 4.1–4.2; 15 rules) is in `BDPT-ULRF∖ULRF_CF`.
`E2` is a **negative/boundary** witness: all its branches are computable/ultimately periodic, its branch tree has no dead ends, and it satisfies none of the `GA`/`NGA` predicates; it is not positive-rate evidence and does not close `O-W9B-1`.

### 4.5 Finite-prefix verification of `E2` [E]/[H]

`w9b_ulrf.py` serializes `tables/E2_ulrf.json` (SHA-256 `c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`), and the independent checker re-implements stepping from the JSON (no producer import). Verified finitely:
- **Branch tree to depth 6:** reachable branch-phase records at depths `0..6` have counts `1,2,3,4,5,6,7` and equal the analytic prefix set `Pref(B(E2))` at every depth. Explicitly, depth 6 records are `{000000, 000001, 000011, 000111, 001122, 012333, 333333}`; depth 7 (checked in the producer diagnostic, though results store depth 6) adds `0000000, 0000001, 0000011, 0000111, 0001112, 0011223, 0123333, 3333333`.
- **BDPT discipline on the finite cone:** `bad_states_seen = 0` (no mixed/nondeterministic-deterministic/duplicate-label reachable state), `dead_ends_reachable_count = 0`, deterministic closure max `11` steps at depth 6 (cap 80).
- **Lassos:** `0^ω` (12 steps, record `0^12`), `3^ω` (record `3^12`), `0^2 1^2 2^2 3^ω` (record `001122333333`), `0123^ω` (record `012333333333`) all end at branch phases with the expected records.
- **Invalid extensions:** reading `1` after all `A`s consumed, `2` prematurely, `2` after all `B`s consumed, `3` prematurely, `0` after switching, and `3` after zeros are all non-branch transitions (not nodes of the branch tree).
- **Type codes:** `e(v_w)` is injective, prefix-free across depths `0..6`, and has length `4|w|+1`.
- **Independent tests:** 9 unittest methods pass; producer deterministic across two `PYTHONHASHSEED` values (`results.json` SHA-256 `ab7608b422e746857c7abe444c7b20e28d5183bddb878350a04a4bc0f52e3339`).
- **VASS / TM checks:** `VASS_example.json` (SHA-256 `1ac94eadf9b388de281776a58b15e3431d13a11be6a522e258f1f7f27545e4f3`): `1320` monotonicity checks, block return, Dickson replay, finite return windows `1,5,42`; TM→semi-Thue sample: 24 rules, max LHS 2 / RHS 3, 6 steps with unique-rule correspondence and zero rules at halt.

The non-ω-context-freeness of `B(E2)` and the invariant/dead-end claims for all depths are symbolic proofs above, not machine-checked.

---

## 5. Branch-language characterization and what remains for a positive table

### 5.1 The TM→semi-Thue compilation lemma (W7-A A3, re-checked)

**Lemma 5.1 (TM→semi-Thue; W7-A A3) [W7-A]/[D]/[E].** Let `M` be a finite deterministic one-tape TM with tape alphabet `Γ_T` (containing a blank `_`), states `Q`, transitions `(q,a)→(q',b,D)` (`D∈{L,R}`). Encode a configuration as the word `$ u (q,a) v $` with atomic head token `(q,a)`. Define the finite semi-Thue system with four rule forms per transition and each `c∈Γ_T`:
- `D=R`: `(q,a)c → b (q',c)`; at the right end `(q,a)$ → b (q',_)$`;
- `D=L`: `c(q,a) → (q',c)b`; at the left end `$(q,a) → $(q',_)b`.
Then on every nonhalting valid configuration exactly one rule is applicable, and applying it yields the next TM configuration; on a halting configuration (state `H` not appearing as a rule's state, or undefined transition) no rule is applicable. The system is finite, length-bounded (LHS ≤2, RHS ≤3), and applied uniformly at every site.

*Proof.* A valid configuration has exactly one head token `(q,a)`. If `q` is nonhalting and the next tape symbol is `c` (or `$` at the right end), exactly the rule for `(q,a)` and that `c` (or the end rule) matches at the unique site; no other rule's LHS contains `(q,a)` or `(q',c)` at a different position. The four rule forms implement the left/right moves and blank extension as displayed. ∎

*Lab re-check this pass [E]/[H]:* `compile_tm_sample()` in `w9b_ulrf.py` compiles a 2-state/3-tape-symbol sample TM (`6` defined transitions) to `24` semi-Thue rules (max LHS `2`, max RHS `3`); on `$ (q0,0) 1 0 $` it verifies `6` TM steps with exact one-rule correspondence and zero applicable rules at the halting word `$ 0 1 1 1 (H,_) $`. This is a finite sample, not a proof of a machine-checked universal verifier.

### 5.2 Exact branch-language characterization

**Theorem 5.2 (branch languages of finite BDPT ULRFs) [D]/[O].** Let `Λ` be a finite label alphabet. The class of branch languages `B(𝔘)` of finite effective BDPT ULRFs over `Λ` with finite record alphabet containing `Λ` and computable canonical type map is exactly the class of path sets `[T]={p∈Λ^ω:∀n\,p↾n∈T}` of decidable prefix-closed trees `T⊆Λ^*`, i.e., the `Π⁰₁` classes over `Λ`.
- **(⇒)** For `𝔘∈BDPT-ULRF`, `T_B(𝔘)` is decidable by W8-B D2 (simulate the finite deterministic closures; phase-termination makes each halt), and `B(𝔘)=[T_B(𝔘)]` is closed.
- **(⇐)** Given a decidable prefix-closed `T⊆Λ^*`, let `D_T` be a deterministic one-tape TM deciding membership in `T` (halting on every input). Compile `D_T` by Lemma 5.1 to a finite semi-Thue system `R_T`. Build the BDPT ULRF with branch-phase words `w | Q` (record `w`, branch marker `Q`), branch rules `| Q → λ | Q_λ` for `λ∈Λ` (appending `λ` before `|` and launching a finite deterministic conversion to the TM configuration with input `wλ`), a deterministic run of `R_T`, an accept-cleanup conversion returning to `wλ | Q`, and a reject halting configuration with no applicable rule (a dead end). Then a word `w∈Λ^*` is in `T_B(𝔘_T)` iff every prefix of `w` is accepted, i.e., iff `w∈T` (prefix-closed). Hence `B(𝔘_T)=[T]`.

*Status.* The forward direction is exact. The reverse construction uses two routine finite deterministic compiler components beyond Lemma 5.1: (a) converting `w|Q_λ` to/from the TM configuration word, and (b) cleanup back to the branch phase. Both are finite moving-head scanner tables; neither is hand-enumerated or machine-checked here. Thus Theorem 5.2 is an **existence/compilability characterization conditional on those routine compiler lemmas** (same architecture as W7-A Theorem 7/§5.1); it is not a verified serialized table. It answers `O-W8B-3` at the existence level: no further branch-language class obstruction exists beyond `Π⁰₁`/decidability, and all of `R_c`, `E1`, `E2` are in the realizable class.

**Corollary 5.3 (positive table existence vs. verified table) [D]/[O].** Fix a universal prefix machine `U`, `K=K_U`, and `T_1={σ:∀n≤|σ|∀s≤|σ| K_s(σ↾n)≥n−1}` (W7-A §5.1; W6-B Thm 6 for `R_c`). Then `T_1` is decidable (finite loops `n≤|σ|`, `s≤|σ|`, descriptions `|d|<n−1`; simulate `U_s(d)` for `s` steps), indeed `T_1∈DSPACE(n)` as in Remark 3.5. By Theorem 5.2 there exists a finite BDPT-ULRF `𝔘_{T_1}` with `B(𝔘_{T_1})=R_1={A:∀n K(A↾n)≥n−1}` and computable canonical type map; by W6-B Theorem 6 / W7-A Theorem 7, `R_1` is nonempty, every member is Martin–Löf random and has `K(A↾n)≥n−1`, so under `Ch^gr` every branch has `ι≥1` and noncomputable trace; hence `𝔘_{T_1}` satisfies `GA^{∀∞∃}` and `NGA^{∀∞∃}` (and fails `∀max` by dead ends). **This is an existence theorem, not a verified positive table:** it does not enumerate the finite table of `𝔘_{T_1}`, its seed, or check finite prefixes against an independent `K_s` reference. The brief's warning "do not equate a computable tree index with a verified local table" applies: `T_1`'s computable tree index (or the compiler's existence) is not a serialized local table. We do not claim a verified positive table (`O-W9B-1`).

### 5.3 Necessary structural properties of any positive finite table

**Proposition 5.4 (unary record / length-determined trace fails) [D].**
1. If `Λ={λ}` is a singleton in a BDPT ULRF (branch rules labelled by the appended record symbol, per-phase labels injective), then at every reachable branch phase at most one branch rule applies; combining with the unique deterministic rule, the derivation from the seed is unique. If infinite, it is computable by simulation, so its graded trace is computable, `ι=0`, and all robust predicates fail.
2. More generally, if the graded operational type at stage `n` is computable from `n` alone (e.g., a unary record `v_{λ^n}` or a record determined by the stage), then every branch has a computable trace and `GA^{∀∞∃}` fails regardless of `Max_∞`. Hence a positive table needs at least two record symbols and a type map whose canonical table at stage `n` encodes branch-dependent record information injectively enough that `K(T_n)` is not `O(\log n)` on every branch.

*Proof.* (1) D1(2)(b) requires pairwise distinct labels among applicable branch rules; with one label there is at most one. (2) `τ(A_n)` is a computable function of `n`; the concatenated trace `T_n` is computable from `n`, so `K(T_n)≤L+O(\log n)`. ∎

**Proposition 5.5 (bounded dead-end height / computable extendibility fails) [D], strengthening W7-A B4/Prop 7.** Let `𝔘` be an effective BDPT ULRF with computable type map and graded chains. Suppose there is a computable function `g:N→N` such that for every reachable branch phase `s` at branch depth `n`, every finite maximal extension of `s` (dead-end history from `s` with no infinite continuation) has at most `g(n)` further branch steps. Then `Max_∞≠∅` implies `B(𝔘)` contains a computable infinite branch, with computable graded trace and `ι=0`; hence all four robust predicates fail. Consequently any positive finite table has **no computable bound on finite-subtree height at level n** (dead ends occur unboundedly deep above branch phases), and the extendibility problem for branch phases is undecidable.

*Proof.* To decide whether a reachable branch phase `s` at depth `n` has an infinite continuation, simulate the finite-branching decidable branch tree above `s` to branch depth `n+g(n)+1`: `s` is extendible iff some node at that depth exists (an infinite path supplies nodes at all depths; a nonextendible `s` has subtree height `≤g(n)`, so no node beyond depth `n+g(n)`). Then construct an infinite history greedily: at each branch phase choose the least label `λ` such that `δ(s,λ)` is defined and extendible (one exists if the current phase is extendible). This is a total computable infinite branch; its graded trace is computable, so `ι=0` and `Comp` holds, refuting the robust predicates. ∎

**Remark 5.6 (what a positive finite table must do — summary).** Combining W7-A, W8-B and W9-B, any finite BDPT ULRF satisfying conflict-robust positive-rate `GA^{∀∞∃}` (under `Ch^gr`, with computable canonical type map) must simultaneously satisfy:
1. **Branch space:** `Max_∞≠∅`; `B(𝔘)` is nonempty and closed; no ultimately periodic branch (W8-B Lemma 3.1) and no computable branch (W7-A Prop 7); hence (by W6-D Prop 3.4) `[T]` has no isolated points and is perfect/uncountable; dead ends exist (W7-A B4).
2. **Not one-stack/ω-CFL:** `B(𝔘)∉ULRF_CF` (W8-B Thm 3.2); it also cannot be realized by `ULRF_2S_frozen(K)` (Proposition 3.3) or `ULRF_1C`. `E2` shows a 15-rule finite table can already leave `ULRF_CF`, so the requirement is realizable, not vacuous.
3. **Not WQO-monotone:** phase dynamics cannot be finite-state, VASS/Petri-net/multiset, or blind multi-counter (Theorem 2.2, Corollary 2.3, Proposition 3.1); the table needs non-monotone guards (e.g., zero-test-like control) and/or non-wqo memory beyond a stack/tape of wqo-state monotone operations. (Bounded queue/counter/space are finite-state, hence excluded; linear-space verifiers are not excluded — Remark 3.5.)
4. **No computable dead-end bound / undecidable extendibility:** Proposition 5.5; the dead-end extension problem is undecidable, and no computable `g(n)` bounds finite-subtree height at level `n`.
5. **Non-degenerate record/type map:** at least two record symbols and canonical tables whose stage-`n` code is not computable from `n` alone (Proposition 5.4); `ι>0` requires `K(T_n)` to track branch-prefix complexity along every branch.
6. **Universal verification:** a positive branch space must exclude every computable and low-rate branch; the canonical realization uses a universal prefix machine `U` and a `K_s`/Martin–Löf-test level `R_c` (W6-B Thm 6, W7-A Thm 7); a decidable tree suffices by Theorem 5.2, and a linear-space verifier suffices by Remark 3.5. A serialized positive table therefore must implement (or compile) a universal verifier; no bounded-cost, context-free, or monotone-counter shortcut exists.
7. **Semantics qualifiers:** all claims are under `Ch^gr`; `∀max` fails necessarily because dead ends exist (W7-A B4); `GA^{∀∞∃}`/`NGA^{∀∞∃}` are trace-effective-noise predicates, not criteria of *organized* generativity (W6-B Thm 8; W7-F/W8-A/W8-K); a positive table would still be a free-noise construction, and no organization criterion is claimed.

### 5.4 Status of the positive table

The positive finite table (`O-W7A-1`/`O-W8B-1`/`O-W9B-1`) remains **[O]** as a **serialized, machine-checked local table**. W9-B's positive-side contribution is:
- exact characterization of the branch-language class (`Π⁰₁`/decidable trees, Theorem 5.2) showing no further language-level obstruction;
- an existence theorem (Corollary 5.3) making explicit that the remaining gap is finite compilation/serialization/verification, not existence or branch-language class;
- the necessary-property list (Remark 5.6) pinning what such a table must implement: universal `K_s` verifier with dead ends, non-ω-CFL control, outside WQO-monotone dynamics, no computable dead-end height, nondegenerate record map;
- the explicit finite table `E2` demonstrating non-ω-CFL branch languages at the finite-table level, but as a negative/boundary witness only;
- no unbounded search and no claim of a verified positive table.

---

## 6. Status ledger, primary sources, failures, limits, open problems

### 6.1 Status ledger (W8-B → W9-B)

| Item | W8-B status | W9-B status |
|---|---|---|
| ω-CFL / one-stack boundary | Theorem 3.2: `ULRF_CF` fails robust `∀∞∃`/`∀max`; includes FC, 1C | inherited unchanged |
| `R_c` non-ω-CFL | Corollary 3.4 | inherited; plus existence realization by Thm 5.2 |
| Explicit finite table in `ULRF_CF∖ULRF_FC` | `E1` (11 rules, ω-CFL non-regular) | inherited; strict chain `FC⊊CF⊊BDPT-ULRF` |
| Explicit finite table outside `ULRF_CF` | none | **`E2`** (15 rules, 15 symbols, seed; branch language `{0^ω,3^ω}∪{0^n1^n2^n3^ω}` not ω-CFL; all branches computable; negative/boundary) |
| WQO/Petri-net boundary beyond ω-CFL | none | **Theorem 2.2, Corollary 2.3**; `ULRF_PN`/VASS/blind multi-counters fail by Dickson + monotonicity |
| Frozen-stack bounded-switch multi-pushdown | `O-W8B-2` open | **Proposition 3.3**: simulated by one Büchi PDA ⇒ ω-CFL ⇒ fails |
| Bounded queue/counter/space | W7-A B1/B3 (volume/control) | **Proposition 3.1** named corollaries; blind unbounded counters by Cor 2.3 |
| Unbounded queue/tag/two-stack | `O-W8B-2` open | **Proposition 3.4**: queue Turing-equivalent **[P]**, 2-tag universal **[P→]**; no impossibility claimed |
| Branch-language class of finite BDPT ULRFs | `O-W8B-3` open | **Theorem 5.2**: exactly `Π⁰₁`/decidable trees (conditional on routine TM compiler; existence level) |
| Positive `GA^{∀∞∃}` finite table | `O-W7A-1`/`O-W8B-1` open | **still open as verified serialized table**; existence via Cor 5.3; obligations explicitly listed |
| Chain semantics | `Ch^gr` correction (W8-B Prop 2.1) | adopted; `O-W8B-4` unchanged |

### 6.2 Primary sources and inherited evidence

**Fetched and read this pass [P].**
1. **M. Blondin, A. Finkel, J. Goubault-Larrecq, "Forward Analysis for WSTS, Part III: Karp-Miller Trees," *Logical Methods in Computer Science* 16(2) (2020), 13:1–13:33.** Read §2 p. 4 and §3 p. 5 (PDF pagination `13:4`, `13:5`): wqo definition ("for every infinite sequence `x_0,x_1,…∈X`, there exist `i<j` such that `x_i≤x_j`"); "`N^d` is well-quasi-ordered by `≤` where `x≤y` iff `x(i)≤y(i)` for every `i∈[d]`"; Petri-net rule `x →^t y ⇔ x≥pre ∧ y=x−pre+post`; "Petri nets are deterministic and have strong-strict monotonicity." Used for Lemma 2.1, Corollary 2.3, Theorem 2.2.
2. **R. Meyer, S. Muskalla, P. Saivasan, *Concurrency theory* — Lecture notes, TU Braunschweig, winter term 2017/2018 (notes dated 4 December 2018).** Read §2–§3: Definition 2.7 (firing relation `M→^t M'` iff `M≥in(t)` and `M'=M−in(t)+out(t)`); **Lemma 3.2 p. 22**: if `M_1→^t M'_1` and `M_2≥M_1`, then `M_2→^t M'_2` with `M'_2≥M'_1` (the fetched PDF has OCR artefacts in the primes; the displayed normalization is faithful to the extracted statement). Used for monotonicity in Theorem 2.2/Corollary 2.3.
3. **S. Guha, I. Jecker, K. Lehtinen, M. Zimmermann, "Parikh Automata over Infinite Words," FSTTCS 2022, LIPIcs 250, 40:1–40:20.** Read p. 11: "Every nonempty ω-regular and every nonempty ω-context-free language contains an ultimately periodic word, which is a simple consequence of them being of the form `⋃_{j=1}^n L_j·(L'_j)^ω`"; Corollary 15 p. 11. Used for the ultimately periodic fact and the Cohen–Gold representation context.
4. **M. Droste, S. Dziadek, W. Kuich, "Logic for ω-Pushdown Automata," preprint dated 31 October 2018 (Information and Computation).** Read pp. 5–6, 11: Definition 3 (Cohen–Gold ω-context-free grammar, Müller/Büchi acceptance); p. 5 "these languages coincide with the class of languages recognized by general ω-pushdown automata, both for Büchi- and Muller-acceptance condition"; **Corollary 8 p. 11**: equivalence of (i) ωSPDA-recognizable, (ii) accepted by some ω-pushdown automaton, (iii) contained in the ω-Kleene closure of context-free languages, (iv) generated by a Müller-accepting ω-context-free grammar, (v) generated by a Büchi-accepting ω-context-free grammar in 2-Greibach normal form. Used for D1 classes, Theorem 4.2, Proposition 3.3.
5. **M. Bravetti, M. Carbone, G. Zavattaro, "On the Boundary between Decidability and Undecidability of Asynchronous Session Subtyping," Theoretical Computer Science (journal header; volume/year not present in the fetched extract).** Read Definition 4.1 p. 30 (queue machine `(Q,Σ,Γ,$,s,δ)`), p. 30 "Queue machines are Turing-equivalent [15]"; p. 35 Theorem 4.2 ("Given a single consuming queue machine `M` and an input `x`, the termination of `M` on `x` is undecidable"). Used only for Proposition 3.4 (no impossibility claimed for unbounded queues).
6. (Context only, not load-bearing) **P. Cholak, *Lectures on Effective Randomness* / R. Downey, *Five Lectures on Algorithmic Randomness*** facts (`R_c` nonempty `Π⁰₁` ML-random class; Schnorr) inherited from W6-B/W7-A **[P→]**; **M. Cook, "Universality in Elementary Cellular Automata," Complex Systems 15(1) (2004) 1–40** tag/cyclic-tag universality and Rule 110 inherited from W7-A **[P→]**; **W. Thomas, "Automata on Infinite Objects," Handbook of TCS Vol. B, pp. 133–191**, Theorem 7.2 p. 163 and Remark 1.17 p. 9 inherited from W8-B **[P→]** (the handbook PDF fetch this pass returned only the first 100 pages and did not reach ch. 4, so Thomas was not re-verified this pass; Guha p. 11 and Droste Cor 8 p. 11 were re-verified and state the needed facts).

**Inherited internal records read in this pass [W].** W8-B D1–D4, Prop 2.1, Lemma 3.1, Theorem 3.2, Cor 3.3–3.4, Theorem 4.1/E1, O-W8B-1..5; W7-A D1–D6, B1–B4, B6, C4, Prop 7, Theorem 7/A1–A3; W6-D Thm 2.1, 3.1, 3.2, Prop 3.4, D3/D4; W6-B Def 1.3, Fact A/B, Thm 6, Thm 8; `orientation.md`. Wave-5 T15/T3 and Wave-4 T2 via W7-A/W8-B/W6-D.

**Search queries and rejected leads.** Queries included "Dickson's lemma well-quasi-order Petri net monotonicity firing sequence ultimately periodic"; "Petri net omega language ultimately periodic run Dickson's lemma"; "well-structured transition systems wqo monotone infinite run periodic"; "multiset rewriting termination Dickson's lemma infinite derivation periodic"; "omega-context-free ultimately periodic nonempty word Cohen Gold"; "intersection of omega-context-free languages ultimately periodic counterexample"; "bounded context switch multi-pushdown automata omega language"; "one-queue automaton Turing complete universal queue machine". Leads rejected or qualified: (i) a general-WSTS statement "wqo + monotonicity gives a pumpable self-covering loop, not necessarily a periodic execution" is about *periodic states*; our theorem only needs the *transition/label word* `uv^ω`, and Petri-net monotonicity gives exactly that (BFG20 p. 5; Meyer et al. Lemma 3.2 p. 22). (ii) A search-supplied intersection counterexample `{a^n b^n c^m d^ω}∩{a^n b^m c^m d^ω}={a^n b^n c^n d^ω}` still consists of ultimately periodic words and does not refute the Cohen–Gold ultimately periodic corollary; we do not claim ω-CFL is closed under intersection (it is not). (iii) The multi-pushdown literature distinguishes bounded context switches, scope-bounded runs, and infinitely many contexts; we did not import a literature theorem, but defined our own frozen-stack class and proved the single-stack simulation. No novelty is claimed for Dickson's lemma, the wqo definition, Petri-net monotonicity, the Cohen–Gold ultimately periodic corollary, or queue/tag universality.

### 6.3 Failed routes / corrections / non-claims

- **Not a positive table.** `E2` is not positive-rate evidence; its branches are all `0^ω`, `3^ω`, or `0^n1^n2^n3^ω`, all computable and ultimately periodic. `E2` has no reachable dead ends, so it also illustrates that non-ω-context-freeness alone does not give dead ends or positive rate (consistent with W7-A B4: a no-dead-end effective ULRF has a computable greedy branch).
- **WQO theorem not a classification.** Theorem 2.2 is a sufficient boundary for WQO-monotone dynamics; zero-test pushdowns are not WQO-monotone (zero tests break monotonicity) and are covered instead by W8-B Thm 3.2. The two boundaries are complementary, not exhaustive: unfrozen two-stack/queue/Turing-like memory is outside both. We do not claim that every non-WQO-monotone fabric, or every Petri/VASS ω-branch language, is non-ω-CFL.
- **No closure claim for ω-CFL intersection.** We only use the Cohen–Gold representation and finite union/right quotient closure of CFLs; we do not claim ω-CFL is closed under intersection (it is not).
- **No claim of an explicit verified positive table or universal verifier table.** Corollary 5.3 is an existence argument conditional on the routine compiler lemma; it does not enumerate `𝔘_{T_1}` or machine-check `K_s`. The lab's TM→semi-Thue check is a 6-step sample, not the verifier.
- **No claim that `ULRF_PN`'s ω-branch languages are non-ω-CFL.** Lemma 2.4 only shows its *finite complete-return* language can be non-context-free; the ω-language question is open.
- **No unbounded search.** All lab checks are finite depths/grids (`DEPTH=6`, markings `{0..3}^3`, return windows `3n≤9`, 6 TM steps); no search for tables or witnesses was run.

### 6.4 What is proved / machine-checked / not verified

**Proved [D]:** Definitions D1–D4; Lemma 2.1 (Dickson); Theorem 2.2 (WQO-monotone boundary, four robust predicates); Corollary 2.3 (Petri/VASS/multiset/blind multi-counter boundary); Lemma 2.4 (VASS non-CFL complete-return language); Propositions 3.1–3.4 (bounded capacity, zero-test vs blind counters, frozen-stack bounded switches, unbounded queue/tag no-boundary remarks); Theorem 4.1 (`E2` invariants/BDPT/branch language); Theorem 4.2 (`B(E2)` not ω-CFL); Corollary 4.3 (strict chain of classes); Lemma 5.1 (TM→semi-Thue compilation, recalled); Theorem 5.2 (branch-language characterization, conditional on routine compiler components); Corollary 5.3 (positive-table existence vs verified table); Propositions 5.4–5.5 and Remark 5.6 (necessary properties).

**Machine-checked [E]/[H]:** serialized `E2` and `VASS_example` tables; `E2` syntax and per-phase labels; branch-tree depth 6 records equality with analytic prefix (`1..7` counts), zero reachable bad states/dead ends, deterministic cap; lasso simulations; invalid-extension checks; type-code injectivity/prefix-freeness/length; VASS monotonicity 1320 checks, block return, Dickson pair/replay, finite return windows `1,5,42`; TM→semi-Thue sample 24 rules/6 steps; 9 independent unittests pass; deterministic producer hashes.

**Not proved / not verified:** no serialized positive `GA^{∀∞∃}` table; no universal-machine verifier table; no machine check of non-context-freeness, Kolmogorov complexity, randomness, or infinite branches; the block encoding of `MR`/VASS into semi-Thue BDPT tables is sketched only; the configuration-conversion/cleanup compiler components in Theorem 5.2 are not serialized; no exact classification of Petri/VASS ω-branch languages; no boundary for unfrozen two-stack/queue/tag/two-counter, or for `ULRF_CF` without BDPT; organized generativity remains open.

### 6.5 Residual risks

1. **Positive table remains open (main risk).** W9-B proves boundaries, a characterization, and a negative finite table; do not cite W9-B as a verified positive `GA^{∀∞∃}` table.
2. **Compiler dependence of Theorem 5.2 and Corollary 5.3.** The characterization/existence result relies on the TM→semi-Thue compilation Lemma 5.1 and routine conversion/cleanup scanners. Those are standard finite constructions (W7-A A3; sample-checked in the lab) but not fully serialized or machine-checked; the positive table itself is not constructed.
3. **WQO hypothesis is semantic/non-computable.** `φ` and `≤` need not be computable; the theorem produces a periodic word by classical existence, not an effective procedure to find it from the fabric. This is fine for impossibility, but `Theorem 2.2` should not be read as an algorithm.
4. **No periodic-state conclusion.** Theorem 2.2 gives ultimately periodic histories, not periodic markings; in Petri nets with a strict increase in a Dickson pair, markings grow across repeats.
5. **`Ch^gr` convention.** All `∀∞∃` claims use graded chains; under W5's literal unrestricted `Ch`, the predicates trivialize (W8-B Prop 2.1). Prior-wave `∀∞∃` failures must be cited under `Ch^gr` (`O-W8B-4`).
6. **`E2` negative-only.** `E2`'s branch language is not ω-CFL, but all branches are computable; it says nothing positive about rate or dead ends.
7. **Source scope.** Cohen–Gold/Thomas Theorem 7.2 was not re-fetched this pass (handbook fetch truncated before ch. 4); we rely on W8-B's verified ledger **[P→]** plus Guha p. 11 and Droste Cor 8 p. 11 **[P]**. `ULRF_PN`'s ω-language non-context-freeness is not established. Queue/tag universality is cited from **[P]**/**[P→]** but not needed for any negative theorem.
8. **Finite labs.** Depth-6 branch tree, `{0..3}^3` monotonicity grid, length-9 return windows, 6-step TM sample: finite diagnostics only; windows can mask infinite behavior.
9. **No physical/geometry/agency/selection claim.** Nothing here asserts dimension, curvature, geometry, quantum structure, selection or a biological interpretation; ULRF/VASS carriers are mathematical models.

### 6.6 Open problems

- **(O-W9B-1)** Serialize a positive finite BDPT ULRF for `T_1` (or `T_c`): fix an explicit small universal prefix machine `U` (with an explicit finite interpreter table), an explicit decider `D_T`, generate `tables/Epos_ulrf.json` and seed, and machine-verify finite prefixes against an independent `K_s` reference. This closes `O-W7A-1`/`O-W8B-1`; Theorem 5.2 and Corollary 5.3 reduce it to explicit finite compilation/verification.
- **(O-W9B-2)** Characterize the exact class of ω-branch languages of `ULRF_PN` (Petri/VASS/multiset fabrics). Is every such ω-language ω-CFL? Does every nonempty Petri-net Büchi language contain an ultimately periodic firing sequence with acceptance? (Our Theorem 2.2 handles nonemptiness of infinite firing sequences; Büchi acceptance on states/transitions needs an acceptance-aware Dickson argument, not proved here.)
- **(O-W9B-3)** Beyond `ULRF_CF` and WQO-monotone: settle restricted classes such as two-stack with bounded but non-frozen alternation, one-queue with bounded reversals, pushdown + zero-tested counter, or visibly pushdown + counter; and characterize branch languages of non-BDPT effective ULRFs (where labels need not determine a history and a Kleene tree can hide behind a trivial label language).
- **(O-W9B-4)** Reconcile graded vs unrestricted chain semantics across Waves 5–7 in the manuscript/prior notes (no prior files edited here).
- **(O-W9B-5)** Organized (non-noise) generativity criterion and whether any finite local table can satisfy it with multi-resource joint construction; unchanged from W6-B/W7-F/W8-A/W8-K, not addressed by trace-effective ULRF predicates.
- **(O-W9B-6)** Machine-check/formalize the WQO boundary and the E2 non-ω-CFL proof in Lean (finite combinatorial core: Dickson for fixed `P`, monotonicity, E2 invariant; the non-CFL proof is symbolic).

### 6.7 Validation, files, commands

**Created files (this lane only):**
- `notes/computation_as_spacetime/wave9/W9-B_ulrf_positive_or_boundary.md` (this note).
- `experiments/computation_as_spacetime/wave9/W9_B_ulrf/w9b_ulrf.py` (deterministic producer; stdlib only).
- `experiments/computation_as_spacetime/wave9/W9_B_ulrf/tables/E2_ulrf.json` (serialized E2 table; 15 symbols, 15 rules, seed; SHA-256 `c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`).
- `experiments/computation_as_spacetime/wave9/W9_B_ulrf/tables/VASS_example.json` (serialized VASS; SHA-256 `1ac94eadf9b388de281776a58b15e3431d13a11be6a522e258f1f7f27545e4f3`).
- `experiments/computation_as_spacetime/wave9/W9_B_ulrf/results.json` (producer output; SHA-256 `ab7608b422e746857c7abe444c7b20e28d5183bddb878350a04a4bc0f52e3339`).
- `experiments/computation_as_spacetime/wave9/W9_B_ulrf/tests/test_w9b_ulrf.py` (independent checker; 9 unittest methods; does not import producer).
- `experiments/computation_as_spacetime/wave9/W9_B_ulrf/README.md` (lab guide and non-claims).

**Modified prior files:** none by this lane. **No commit; no staged files.** (Other Wave-9 lanes have their own untracked files in the same directories; not touched here.)

**Commands run (from the lab directory):**
```bash
cd experiments/computation_as_spacetime/wave9/W9_B_ulrf
python3 w9b_ulrf.py
python3 -m unittest discover -s tests -v
PYTHONHASHSEED=1 python3 w9b_ulrf.py && sha256sum results.json
PYTHONHASHSEED=987 python3 w9b_ulrf.py && sha256sum results.json
```
Results: producer exit 0, `ALL_CHECKS_PASS: True`; `E2_ulrf.json` SHA-256 `c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`; `VASS_example.json` SHA-256 `1ac94eadf9b388de281776a58b15e3431d13a11be6a522e258f1f7f27545e4f3`; `results.json` SHA-256 `ab7608b422e746857c7abe444c7b20e28d5183bddb878350a04a4bc0f52e3339` (byte-identical under both `PYTHONHASHSEED` values); **9/9 independent unittests pass**; depth-6 records counts `1,2,3,4,5,6,7`; `dead_ends_reachable_count = 0`; `max_deterministic_steps_seen = 11`; `vass_monotonicity_checks = 1320`; TM sample `6` steps, `24` rules; all boolean checks true.

### 6.8 Manifest

- **Primary question addressed:** W9-B — verified positive ULRF table or stronger boundary. W9-B chose the strengthened-boundary disjunct and adds: WQO-monotone/Petri-net boundary (Theorem 2.2, Corollary 2.3), named bounded/multi-stack class spectrum (Propositions 3.1–3.4), explicit finite BDPT table `E2` whose branch language is not ω-context-free (Theorems 4.1–4.2), branch-language characterization (Theorem 5.2), positive-table existence-vs-verification distinction (Corollary 5.3), and necessary properties of any positive table (Propositions 5.4–5.5, Remark 5.6).
- **Files:** listed in §6.7. Only new Wave-9 files; prior files untouched; no commit; no staged files.
- **Validation summary:** deterministic stdlib producer + independent unittest checker; 9/9 tests pass; hashes recorded; finite checks only (no `K`, randomness, non-context-freeness, noncomputability, infinite branch, or universality machine-checked).
- **Residual risk summary:** positive table still open; characterization/existence depends on un-serialized routine TM compiler; WQO condition semantic/non-effective; no periodic-state claim; `Ch^gr` convention; `E2` negative only; primary source scopes; finite labs; no physical claim.
