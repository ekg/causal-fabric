# W6 Consistency Corrections — Occurrence, Relative Realization, Erasure Witness, and Singleton/MDS Wording

*Wave-6 correction note. Read `DIRECTION.md` and `notes/computation_as_spacetime/wave6/WAVE6_BRIEF.md` first. Only the targeted living files (`manuscript_causal_fabric.md`, Wave-2 `T8_objects_identity_replacement.md`, Wave-5 `SYNTHESIS_WAVE5.md`, Wave-5 `T13_uniform_geometry_task_forcing.md`) and this new note were touched. No commit; no staged files; all other historical files are preserved unchanged.*

## 0. Orientation record (per `AGENTS.md` / `WAVE6_BRIEF.md`)

1. **Conceptual question (`DIRECTION.md`).** What must a complete causal fabric possess for coherent sustained computation, and how should realization, identity and resource claims be stated so that local operational regions are not silently identified with global history-preserving embeddings? These corrections remove four internal mathematical inconsistencies that could otherwise corrupt later synthesis: occurrence in non-hereditary families, induced-versus-global realization, the printed erasure witness, and the binary Singleton/MDS reading.
2. **Alternatives and assumptions held open.** The corrected statements keep the Wave-2 layered possibility-fabric carrier and its poset/prime-event-structure specializations, with heredity treated as an explicit regime; a realization is local/relative to the induced support, while `E` is a whole-fabric global embedding. No clock, foliation, metric, dimension or physical lift is introduced. The coding correction is confined to binary erasure codes under the stated `(n,f,b)` regime and does not claim an exact linear-regime redundancy function.
3. **What counts as advance / boundary / failure.** Advance here is exact consistency: clear separation of local realization from global history preservation, a valid finite witness for relative realization, a valid erasure collision, and a correct statement of which coding claim is true (Singleton bound) and which is false (asymptotic tightness/O(1) redundancy/fixed-alphabet MDS families of unbounded length). Failure would be leaving an old wording that contradicts the definitions or reading the preserved historical files as if they had been rewritten.
4. **Avoiding proxy progress.** This note is not a theorem count or a new result; the measure is whether each named blocker is eliminated, every dependent sentence is reconciled, and `git diff --check` plus targeted greps show no remaining defective claim in the living targets.
5. **Unresolved and redirection.** No new open mathematical problem is claimed here. Residual historical tensions not in this task remain explicitly preserved: T8 D1 uses a hereditary-family carrier whereas the manuscript's Wave-2 D1 correction keeps non-hereditary rooted families for causal-order witnesses; T8 D4 condition (iii) is literal (`im B ⊆ ↑ im A`) and the Wave-5 R6 strict-interior correction remains a scope qualification, not rewritten into D4. These do not affect the corrected D3/D4 witness because the witness uses a trivial boundary and disjoint supports.

## 1. Occurrence in non-hereditary families

**File:** `manuscript_causal_fabric.md`

- **Old wording (D4, §2.1):** `$e$ occurs iff $\{e\}\in\mathcal C$;` and in §8 item 1: `on a rooted hereditary family every singleton is admissible`.
- **Reason:** In a non-hereditary rooted configuration family, an event may occur in a configuration `C` without its singleton `{e}` being admissible. The Wave-1/2 carrier explicitly moved to non-hereditary rooted families for posets and disjunctive causation, so the singleton formula misstates occurrence there.
- **Corrected statement (D4):** `$e$ occurs iff there exists $C\in\mathcal C$ with $e\in C$ (non-hereditary families need not contain the singleton $\{e\}$);`
- **Adjacent qualification (§8 item 1):** `on a rooted hereditary family in which every event occurs, every singleton is admissible, so forcing and configuration-local forcing are identities.` The D1 paragraph already carried the `in which every event occurs` qualifier and was left consistent. No other occurrence-singleton wording occurs in the manuscript or in Wave-2 T8 (the remaining “singleton” uses in T8 concern uniqueness or strong modules, not occurrence).

## 2. Realization relative to the induced support versus whole-fabric `E`

**File:** `notes/computation_as_spacetime/wave2/T8_objects_identity_replacement.md` (and summary in `manuscript_causal_fabric.md` §5.8)

- **Old wording (D3):** `A realization of $O$ in $\mathcal F$ is an injective history-preserving embedding $\iota:O\hookrightarrow\mathcal F$ (order/label preserving, mapping configurations to configurations and injective on each configuration; for posets, an induced order embedding).`
- **Reason:** If “mapping configurations to configurations” is read globally (global down-sets in a poset fabric), the replacement witness `A={a,b}` (`a<b`), `B={c,d}` (`c<d`), cross relation `a<c` fails: `{c}` is not a global down-set of the fabric because `a<c` is an external predecessor, so `B` could not realize the 2-chain. Yet `B` is exactly the intended successor region in the future of `A`. A realized region must be judged against the induced subfabric on its support, not against global down-closure.
- **Corrected D3:** A realization is an injective order/label-preserving-and-reflecting map `ι:O↪F` whose configurations are preserved **relative to the induced subfabric on its support** `S=im ι`: for event-structure carriers, `C_F|_S = {C∩S : C∈C_F}` and `{ι(C) : C∈C_O} = C_F|_S` (images of configurations lie in the restriction of `C_F` to the image support; `ι` is injective on each configuration); for poset fabrics, where `C` is the family of finite down-sets, this is exactly an induced order embedding. Global down-closure in `F` is not required because a successor region may have external causal predecessors; the whole-fabric history-preserving embedding `E` of §2.1 is the strictly stronger global notion.
- **D4 witness proof (§3.1) corrected:** The fabric is the poset on `{a,b,c,d}` with relations `a<b`, `a<c`, `c<d`, whose global down-sets are `∅,{a},{a,b},{a,c},{a,b,c},{a,c,d},{a,b,c,d}`. With `A={a,b}` and `B={c,d}`, the restriction to `B` is `∅,{c},{c,d}`; hence `{c}` is a **relative** configuration of the induced support `B` though not a global down-set because `a<c`. Both `A` and `B` therefore realize the 2-chain, `B⊆↑A`, `A∩B=∅`, and `A⇒B` is a replacement step through the trivial interface. The proof also records that `B` is not a whole-fabric `E`-copy because the pointed causal history of `c` in `F` contains the external predecessor `a`. The nonempty-boundary witness was made explicit with schema boundary `∂O={p}` (bottom) and image `{a}` shared by `A={a,b}` and `B={a,c}` (`a<b`, `a<c`, `b∥c`). Proposition 3.1's sentence “no event is preserved” was narrowed to “no interior event is preserved (only the handed-over interface `j(∂O)` is shared)”, matching the stated nonempty-interface witness.

### Section 2.1 implications checked and made consistent with global `E`

- The `E` row was clarified as **whole-fabric history-preserving embedding**: injective, order/label-preserving-and-reflecting, maps every **global** configuration of `F` to a global configuration of `F'`, and pointed causal history of `f(x)` in `F'` is isomorphic to that of `x`. It is explicitly noted to be strictly stronger than the relative-support realization in D3.
- Item 2 now states `R ⇒ E ⇒ I` remains valid, notes that realization is weaker than `E` (the `B={c,d}` witness is a realization but not an `E`-copy), and retains the `I ⇏ E` 2-antichain-to-2-chain witness.
- **`W1` re-check:** Under the clarified global `E`, the old `(N,<)` shift `n↦n+1` is an injective induced order embedding but is **not** an `E`: the global down-set `{0}` maps to `{1}`, which is not a down-set of `(N,<)`, and `↓1≇↓0`. W1 was therefore corrected to the infinite disjoint union of labelled 2-chains with index shift `a_i↦a_{i+1}`, `b_i↦b_{i+1}`, which is a global `E` (preserves all finite down-set configurations and pointed causal histories) and injective but not surjective/reversible. The note records that B2 I3's `(N,<)` shift remains a valid order-embedding witness in its original historical file.
- **Manuscript §5.8:** The sentence “A realization of schema `O` is an injective history-preserving embedding” was replaced by the relative-support definition and explicit distinction from whole-fabric `E`; the witness now states `A={a,b}` (`a<b`), `B={c,d}` (`c<d`), only cross relation `a<c`, and explains `{c}` is a relative configuration of the induced support `B` but not a global down-set. The “Preservation vs dynamics” paragraph was reconciled: the global-`E` non-reversible witness is now the disjoint-2-chain shift (T8 W1), and the `n↦n+1` order embedding is noted as not a whole-fabric `E`. The §1 label “E (history-preserving embedding)” was clarified to “E (whole-fabric history-preserving embedding)”.

## 3. Two-state erasure witness

**File:** `notes/computation_as_spacetime/wave2/T8_objects_identity_replacement.md` §3.3

- **Old wording:** `valid states $\{00,11\}$ (or $\{01,10\}$), damage deletes the first bit; both records are $?0$; exact restoration ... is impossible, while functional repair to the canonical state $00$ is possible for both.`
- **Reason:** As established in Wave-3 R4 §3 (and re-checked in Wave-5 R6 §2.2), deleting the first bit from `{00,11}` leaves records `0` and `1` (injective), and from `{01,10}` leaves `1` and `0` (injective); neither set is an erasure collision. The formal Proposition 3.3 (damage-record injectivity) was unaffected; only the printed witness was wrong.
- **Corrected statement:** Valid states `{00,10}` (or `{01,11}`). Deleting the first bit from `{00,10}` gives record `?0` for both states; from `{01,11}` gives `?1` for both. The record map is non-injective; exact restoration of which valid state occurred is impossible, while functional repair to canonical `00` (respectively `01`) is possible for both. The old pair is retained only in an explicit erratum parenthesis naming Wave-3 R4 and Wave-5 R6.

## 4. Binary Singleton lower bound versus asymptotic tightness / MDS

**Files:** `notes/computation_as_spacetime/wave5/SYNTHESIS_WAVE5.md` §5; `notes/computation_as_spacetime/wave5/T13_uniform_geometry_task_forcing.md` orientation and ledger table; `manuscript_causal_fabric.md` §14 T13 bullet.

- **Old wording (SYNTHESIS_WAVE5 §5):** `Singleton m≥n+f is false for f≥2 at b=1; MDS needs growing alphabet.`
- **Reason:** The Singleton inequality `m≥n+f` (for `|C|=2^n`, minimum distance `≥f+1`, length `m`) is a true general lower bound on code length at every alphabet size, including `b=1`. What fails at `b=1`, `f≥2`, is **asymptotic tightness** of that bound: binary codes require redundancy `r_2(n,f)=Θ(f log₂(n/f))` for `2≤f=o(n/log n)` (in particular `Ω(f log n)` at fixed `f≥2`), not `O(1)` redundancy, and fixed-alphabet MDS families of unbounded length do not exist; MDS families require a growing alphabet. T13's theorem already proved this; the synthesis sentence misstated it as the bound being false.
- **Corrected SYNTHESIS_WAVE5 §5:** `minimum redundancy is Θ(f log₂(n/f)) for 2≤f=o(n/log n) (in particular Ω(f log n) at fixed f≥2, not f); the Singleton lower bound m≥n+f is true but not asymptotically tight at b=1 for f≥2 (so O(1) redundancy is false, fixed-alphabet MDS families of unbounded length are false, and MDS needs a growing alphabet).`
- **T13 ledger table:** Split the old single row `Singleton m≥n+f tight at b=1 for f≥2 | false` into:
  - `Singleton bound m≥n+f at b=1 | true (general Singleton bound)`; and
  - `Singleton bound m≥n+f asymptotically tight at b=1 for f≥2 (i.e. O(1) redundancy, fixed-alphabet MDS families of unbounded length) | false; r_2(n,f)=Θ(f log₂(n/f)) for 2≤f=o(n/log n), at fixed f≥2 m≥n+Ω(f log n); MDS needs a growing alphabet.`
  The orientation failure bullet was also clarified from “using Singleton `m≥n+f` at `b=1`” to “treating the Singleton `m≥n+f` bound at `b=1` as tight (the bound is true, the tightness claim is false)”. T13 §2 law and line 55 already stated the tightness failure correctly and were left unchanged.
- **Manuscript §14 T13 bullet:** Replaced the vague “correcting the `b=1` Singleton reading” with the same explicit statement: `Binary erasure minimum redundancy is Θ(f log(n/f)) for 2≤f=o(n/log n) (hence Ω(f log n) at fixed f≥2, not f); the Singleton lower bound m≥n+f is true at b=1 but not asymptotically tight for f≥2, so O(1) redundancy and fixed-alphabet MDS families of unbounded length are false and MDS needs a growing alphabet.`

## 5. Checks and evidence

### Exact finite checks

`python3` exact enumeration of the D3/D4 poset witness gave:

- global down-sets: `[], ['a'], ['a','b'], ['a','c'], ['a','b','c'], ['a','c','d'], ['a','b','c','d']`;
- restriction to `A={a,b}`: `[], ['a'], ['a','b']`;
- restriction to `B={c,d}`: `[], ['c'], ['c','d']`;
- `{c}` is **not** a global down-set; `B⊆↑A` is `True`.

The erasure check gave `{00,10} → ['0','0']` (collision) and `{01,11} → ['1','1']` (collision); the old pairs `{00,11} → ['0','1']` and `{01,10} → ['1','0']` are injective (not erasures). The W1 disjoint-2-chain shift is verified analytically: no cross-chain relations, the map preserves/reflects order and labels, maps each finite down-set to a finite down-set, and has no preimage for events in chain 0.

### Commands run and observed results

1. `git diff --check` — exit 0, no whitespace errors.
2. Grep for old occurrence wording in `manuscript_causal_fabric.md` and `T8_objects_identity_replacement.md`: no `occurs iff` singleton formula remains; only qualified hereditary statements (`in which every event occurs, every singleton is admissible`) remain.
3. Grep for `Singleton.*false for|Singleton ... tight|Singleton reading` in `manuscript_causal_fabric.md`, `SYNTHESIS_WAVE5.md`, `T13_uniform_geometry_task_forcing.md`: no remaining defective wording.
4. Grep for `injective history-preserving embedding` / `realization of schema.*injective history-preserving` in the two corrected files: no remaining realization–`E` identification.
5. Grep for `00,11|01,10|00,10|01,11` in T8: only the corrected witness and its explicit erratum parenthesis; old pairs appear only as the labelled erratum, not as a live witness.

## 6. Preservation statement and residual notes

- **Preserved unchanged:** all other historical files, including Wave-1 `B2-identity-equivalence.md`, Wave-2 `T8` files other than the targeted file, Wave-3 `R4_repair_lineages.md` and `R7_visuals.md`, Wave-5 `R6_repair_generativity.md` and `R14_uniform_repair_geometry.md`, and the Wave-6 brief/log/files other than this note. Their old wordings and errata records remain available as historical evidence. No commit; no staged files.
- **Residual scope notes:** T8 D1's carrier is still phrased as a hereditary family (for its printed prime/poset special cases) while the manuscript keeps the Wave-2 non-hereditary correction; this task did not rewrite D1. T8 D4 condition (iii) remains the literal future-containment condition; the Wave-5 R6 strict-interior qualification remains a separate recorded scope correction. The T8 W4 sentence about “descendant support” was not altered; its `E` example remains valid under the clarified global `E` because the first two events of the 3-chain have global down-set histories isomorphic to the 2-chain.

## 7. File manifest

- Modified: `manuscript_causal_fabric.md` (D4 occurrence; §8 ledger qualifier; §1 E label; §5.8 preservation/objects paragraphs; §14 T13 singleton wording).
- Modified: `notes/computation_as_spacetime/wave2/T8_objects_identity_replacement.md` (D3; E row; §2.1 item 2 and W1; Prop. 3.1 wording; §3.1 witness proof; §3.3 erasure witness).
- Modified: `notes/computation_as_spacetime/wave5/SYNTHESIS_WAVE5.md` (§5 binary coding correction).
- Modified: `notes/computation_as_spacetime/wave5/T13_uniform_geometry_task_forcing.md` (orientation failure bullet; ledger table rows).
- Created: `notes/computation_as_spacetime/wave6/W6_CONSISTENCY_CORRECTIONS.md` (this note).
