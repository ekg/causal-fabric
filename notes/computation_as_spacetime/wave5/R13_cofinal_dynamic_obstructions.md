# R13 — Infinite / Cofinal Dynamic Obstructions and Repair

*Wave-5 laboratory and theory note, Computation as Spacetime. Timeboxed pass.
Labels: `[D]` derived here; `[S]` exact symbolic statement backed by an
algebraic certificate; `[E]` exact finite computation in
`experiments/computation_as_spacetime/wave5/R13_cofinal_dynamic/results.json`;
`[H]` independent check (producer-side plus unittest recomputation); `[P]`
primary source read this pass; `[P→]` prior internal lane's verified ledger
cited as such. No physical, quantum-gravity, dimensional or agency claim; no
novelty claim.*

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what a causal fabric must
   possess for coherent, extended, generative computation, and insists on
   separating observable behaviour, causal realization and representation.
   Wave-4 T5 made continuation, deadlock, branching, non-gluing and repair
   exact on *finite literal histories* and left their infinite/cofinal
   extension open. This pass asks: when does a dynamic obstruction in an
   infinite fabric have a finite witness, and what escapes require failure of
   compactness or closedness?
2. **Alternatives / assumptions.** (i) The Boolean configuration space
   `2^E` with `C⊆2^E` rooted and target `T⊆C` closed/finitary (product-closed
   in `2^E`); (ii) merely symbolic non-closed/cofinal families such as
   `P_fin(N)` and `P_fin(N)∪{N}`; (iii) arbitrary covers and possibly
   infinite survivors/damage; (iv) T5's Max-based branching vs incompatible
   finite extensions. No global clock, foliation, lattice, metric or
   dimension is assumed. `2^E` compactness for arbitrary `E` uses Tychonoff/
   BPI; countable examples use `2^N` compactness.
3. **Advance / boundary / failure.** Advance: finite-witness criteria for
   continuation and partial-damage repair in closed classes, including
   infinite survivors and infinite damage; a finite-coordinate non-gluing
   witness; a sharp dichotomy between `P_fin(N)` (cofinal non-gluing, no
   maximal configs) and `P_fin(N)∪{N}` (global gluing, unique terminal
   maximal, cofinal repair escape after one-event partial damage); exact
   closed/finitary models where maximality/branching are not finite-certified.
   Boundary: closure/compactness is necessary; non-closed cofinal conditions
   escape; infinite survivor alone does not escape if `C,T` are closed.
   Failure would be treating a finite window as proof of an infinite claim,
   or T5's Max-based branching as equivalent to local branching.
4. **Avoiding proxy progress.** No scalar obstruction count or theorem count
   is progress. The content is the exact quantifier boundary, explicit
   finite witnesses/escapes, and independent checks; finite windows are
   reported with their boundary artifacts.
5. **Unresolved / redirection.** Characterize non-closed families in which
   particular obstructions still have finite witnesses; finite certification
   of maximality; free open-ended generativity (untouched; one-step base
   case only); non-compact local-state escapes are T4's, not recomputed here;
   no Lean formalization in this pass.

## 1. Definitions and exact finite models

Extend T5 verbatim to arbitrary `E` (`C⊆2^E` rooted, `T⊆C`):
`Live_T(s) ⇔ ∃k∈T (s⊆k)` for arbitrary partial `s⊆E`;
`Dead_C(h) ⇔ h∈C` inclusion-maximal in `C`; `Sterile_T(h) ⇔ h∈C ∧ ¬Live_T(h)`;
`B_C(h) ⇔ |{k maximal in C : h⊆k}|≥2`;
a compatible family `(s_i∈F_C(U_i))` over a cover `{U_i}` of `E` is
**ungluable** iff `X=⋃_i s_i∉C` (unique amalgamation criterion);
repair for `h∈C∩T`, damage `D⊆h`, survivor `s=h\D` is
`Repair(h,D) ⇔ ∃k∈T∩C_{-D} (s⊆k)`, where `C_{-D}={c∈C:c∩D=∅}`.

**Exact finite computations `[E,H]`** (`finite_models` in `results.json`):
- *T5 Example A*: `Max(C_A)={ac,bd}`. For `T=C_A`, branching at `∅`, no
  sterile/dead failure. For `T={ac}`, live set `{∅,a,ac}`, dead `ac,bd`,
  sterile `b,bd`, sterile-dead `bd`.
- *T5 Example B*: unique maximal `M=abcd`; four local sections over
  `{ab},{ac},{bc},{d}` are locally valid and overlap-compatible with union
  `abc∉C_B`; zero amalgamations; no branching and no deadlock in the target
  `T={M}`.
- *Parity `E_3`*: 23 literal configurations from the four even triples; four
  maximal assignments; all 23 partial configurations live (`sterile=[]`).
  Join counts `|J_1|=|J_2|=8`, `|J_3|=4`, `L_1=L_2=4`, `L_3=0`, `ord=3`.
  The 2-coordinate cover has valid compatible sections whose union is the odd
  assignment `(0,0,1)∉C`; zero amalgamations. (Coordinate-complement pairs
  are separate minimal non-faces and are not counted as parity obstructions.)
- *T5 Example D*: after `D={x}`, survivor `{y}` is live in original `T_D`
  (since `{y}⊆{x,y}∈T_D`) and `x'` occurs in a fresh good history `{x',y'}`,
  but there are zero repairs; `{y}` is maximal and not in `T_D` in
  `C_{-D}={∅,{x'},{y},{y'},{x',y'}}`.
- *Finite non-hereditary*: `C={∅,{a},{a,b,c}}`; from `{a}`, single-event
  additions `{a,b},{a,c}` are outside `C`, yet `{a,b,c}∈C` extends `{a}`.
- *Finite at-most-one*: `C={∅,{0},{1},{2}}`; three maximal singletons,
  branching at `∅`, singleton cover ungluable.

These reproduce T5's finite separation table; the new content is the
infinite/cofinal boundary below.

## 2. Infinite / cofinal models `[S,E]`

All windows `N=3,5,7` are exact finite families, not approximations of the
infinite claim; each model records its symbolic global status separately.

### 2.1 `P_fin(N)` — cofinal non-gluing and sterility without maximality

`C=T=P_fin(N)` (all finite subsets), rooted, hereditary, non-closed and not
finitary: `[n]={0,…,n-1}∈C` for all `n`, pointwise limit `N∉C`.
- `Max_C=∅` and no deadlocks: every finite set can be extended.
- `B_C(∅)=false` under T5's Max definition, although `a={0}` and `b={1}`
  are incompatible finite extensions and there are unbounded chains. This
  separates local/incompatible branching from maximal branching.
- `T=C` makes every configuration live, but the partial history `s=N` is
  sterile: no `k∈C` contains `N`, while every finite `F⊆N` is itself
  live (`k=F`). No finite witness for sterility of `N`.
- Singleton cover `U_n={n}`, sections `s_n={n}`: locally valid and
  compatible; union `N∉C`; but every finite subfamily has finite union in
  `C` and glues. No finite witness for non-gluing.

Window artifact: for each `N`, `C_W=2^W` (`8,32,128` configs), the full
window `W` is the unique *window* maximal and live configuration, and all
`7,31,127` nonempty subfamilies of singleton sections glue inside the
window. The window masks both global obstructions.

### 2.2 `P_fin(N)∪{N}` — unique terminal success and cofinal repair escape

`C=T=P_fin(N)∪{N}`. Non-closed (finite even prefixes converge to `E_even`
which is neither finite nor `N`); closure is `2^N`.
- `Max_C={N}`; `B_C(∅)=false`. `N` is dead and a terminal success
  (`N∈T`), not a sterile deadlock. Every configuration is live.
- Take good `h=N∈C∩T`, finite partial damage `D={0}`, survivor
  `s=N\{0}` (infinite). No repair: any `k∈C` containing infinite `s` must
  be `N`, but `N∩D={0}≠∅`. Yet every finite `F⊆s` is repairable by
  `k=F` (finite, disjoint from `D`). No finite witness; `s` has no repair.
- Total damage `D=N` gives survivor `∅` and repair `k=∅∈T∩C_{-D}`.
  Thus partial damage can obstruct while total destruction is trivially
  repaired in the same fabric.
- The singleton cover now glues (`N∈C`).

Contrast: adding the unique cofinal top repairs the cofinal non-gluing of
2.1, but creates the cofinal repair escape. The two defects are orthogonal.

Windows: `C_W=2^W`; the survivor `W\{0}` is itself a window configuration
and repairs itself, and all `2^{N-1}` finite sub-survivors are repairable.
The window masks the global repair failure.

### 2.3 `AtMostOne` — closed finitary maximality/branching with no finite certificate

`C={∅}∪{{n}:n∈N}`, defined by all finitary pair-exclusion clauses
`¬x_n∨¬x_m` (`n≠m`); closed, finitary, rooted, hereditary.
`Max_C` is the countably infinite set of singletons; `B_C(∅)=true`;
all singletons dead; with `T={∅}` they are sterile deadlocks, with `T=C`
everything is live/terminal. No finite subset of the defining clauses
certifies `{0}` maximal: any finite clause set `K` omits pairs with some
fresh `m`, and `{0,m}` satisfies `K` and extends `{0}`. Similarly any
finite `K` admits `{0,m,k}` with fresh `m,k`, so no finite `K` makes a
chosen singleton maximal or certifies two maximal extensions. Windows
`N=3,5,7` show `3,5,7` window maxima and finite-subtheory audits with
fresh-pair extensions; the finite window masks the non-finite certification.

### 2.4 `NonHereditaryPairs` — infinite closed finitary single-event failure

`C={∅,{a}}∪{{a,b_n,c_n}:n∈N}`, finitary by clauses
`b_n⇒a`, `c_n⇒a`, `b_n⇒c_n`, `c_n⇒b_n`, and pairwise exclusion of
different indices; closed, non-hereditary (`{b_n}∉C` while
`{a,b_n,c_n}∈C`). From `{a}`, every single-event addition
`{a,b_n}`, `{a,c_n}` is outside `C`, yet `{a,b_n,c_n}∈C` extends it.
`Max_C` is the countably infinite set of triples; `B_C(∅)=B_C({a})=true`;
`Dead_C({a})=false`. Windows `N=1,2,3` confirm exact clause equivalence,
zero single-event extensions, and branching switching from false at `N=1`
to true for `N≥2` (actual global truth is true).

### 2.5 `ClosedRepairFiniteWitness` — infinite survivor still finitely witnessed

`C=2^N` (closed), `T={X:(2∈X)⇒(1∈X)}` (closed finitary). Let
`h=N∈T`, `D={1}`, `s=N\{1}` infinite. No repair: any `k∈T` containing
`2` must contain `1`, but `k∩D=∅` forbids `1`. The finite `F={2}⊆s`
already has no repair, so the obstruction has a singleton finite witness.
This is the positive side of FW-REPAIR: an infinite survivor by itself does
not escape finite witnesses; non-closedness of `C` or `T` does.

## 3. Finite-witness theorems for the closed/finitary class `[D]`

Let `E` be any event set, and equip `2^E` with the product topology.
A set is **closed/finitary** iff it is closed in `2^E`, equivalently
definable by a (possibly infinite) family of Boolean constraints on finite
scopes; `2^E` is compact Hausdorff (Tychonoff; for arbitrary `E` this is the
Boolean prime ideal theorem, and Cowen Thm 3.5 p. 101 shows even finitary
finite-domain CSP compactness is equivalent to BPI over ZF
`[P]`). Finite `E` recovers T5's finite exactness.

**Theorem 1 (FW-CONT, continuation finite witness).** Let `T⊆2^E` be closed.
For any `s⊆E` (possibly infinite, possibly `s∉C`):
`Live_T(s) ⇔ ∀ finite F⊆s ∃k∈T (F⊆k)`.
Hence if `s` is sterile, some finite `F⊆s` is already sterile.
*Proof.* `⇒` trivial. `⇐` For finite `F⊆s`, set
`K_F=T∩{k:F⊆k}`, closed compact. Finite intersections
`K_{F_1}∩…∩K_{F_r}=K_{F_1∪…∪F_r}` are nonempty; compactness/FIP gives
`k∈⋂_{F finite}K_F`, which contains every element of `s`. ∎
(If `T` is only closed relative to `C`, apply the same argument in compact
`C`.)

**Theorem 2 (FW-REPAIR, repair finite witness).** Let `C,T` be closed.
For arbitrary damage `D⊆E` and survivor `s⊆E`, `C_{-D}` and
`T_{-D}=T∩C_{-D}` are closed (`k∩D=∅` is an intersection of coordinate
clopen conditions even for infinite `D`). Therefore
`Repair(s,D) ⇔ ∀ finite F⊆s ∃k∈T (k∩D=∅ ∧ F⊆k)`.
Equivalently `RepObs` iff some finite `F⊆s` is unrepairable. In particular
this holds for infinite survivors and infinite damage.
*Proof.* Apply Theorem 1 with `T_{-D}`; note `s⊆k` iff every singleton,
hence every finite subset, of `s` is in `k`. ∎

**Theorem 3 (FW-GLUE, non-gluing finite-coordinate witness).** Let `C` be
closed, `{U_i}` an arbitrary cover of `E`, and `(s_i∈F_C(U_i))` a compatible
family with union `X=⋃_i s_i∉C`. Since `2^E\C` is open, there is finite
`W⊆E` such that no `c∈C` agrees with `X` on `W`. For each `w∈W` choose an
index `i(w)` with `w∈U_{i(w)}` and `s_{i(w)}(w)=X(w)` (possible because
`W⊆∪U_i` and if `X(w)=1` then `w∈s_i` for some `i`). Then the finite
subfamily `{s_{i(w)}:w∈W}` is already ungluable: any amalgamation `c∈C`
would satisfy `c∩U_{i(w)}=s_{i(w)}`, hence `c(w)=X(w)` on all of `W`,
contradiction. Thus every ungluable compatible family has a finite
subfamily/finite-coordinate witness. ∎
Conversely, `P_fin(N)` shows non-closed `C` can fail this property for all
finite subfamilies (no finite witness).

**Theorem 4 (maximality and maximal branching are not finitary).**
(a) For closed finitary `C`, every `h∈C` has a maximal extension (T4 Thm 2
via compactness/Zorn; `[P→]`). (b) `Dead_C(h)` is not finite-certified:
`AtMostOne` is closed finitary with maximal singletons, yet every finite
subset of its defining pair-exclusion clauses admits a proper extension
`{0,m}` of `{0}`; more generally any finite finitary subtheory mentions only
finitely many coordinates, so a fresh `m` makes `{0,m}` a model. (c) Max-based branching shares this failure; in
non-closed `P_fin(N)`, `Max_C=∅`, so `B_C(∅)=false` though incompatible
extensions and unbounded chains exist. ∎

**Theorem 5 (non-hereditary single-event warning persists).**
`NonHereditaryPairs` is closed finitary, non-hereditary, and `{a}` has no
single-event addition in `C` while extending to infinitely many triples;
`Dead_C({a})=false`. ∎

## 4. Summary: finite witness vs cofinal escape

| Predicate / family | closed finitary class | `P_fin(N)` (non-closed) | `P_fin(N)∪{N}` (non-closed) |
|---|---|---|---|
| continuation `Live_T(s)`, arbitrary `s` | finite `F⊆s` witness (FW-CONT) | no witness for `s=N`, `T=C` | `s=N`? `N∈T` live; damaged survivor repair fails |
| repair after partial damage `D` | finite `F⊆s` witness, even infinite `s,D` (FW-REPAIR) | finite `s` only (no infinite `h` in `C`) | no witness: `h=N,D={0}` cofinal repair escape |
| deadlock / maximality | maximal extensions exist; no finite certificate (`AtMostOne`) | no maximal configs, no deadlock | unique maximal `N` terminal success |
| branching `B_C` (Max-based) | exists; not finite-certified (`AtMostOne`) | false: `Max=∅` though incompatible extensions exist | false: unique `N` |
| ungluable compatible family | finite-coordinate/finite-subfamily witness (FW-GLUE) | no witness: singleton cover, all finite subfamilies glue | singleton cover glues globally |
| single-event test without heredity | fails (`NonHereditaryPairs`) | — | — |

**Finite models vs infinite boundary.** On finite `E` every `C,T` is closed
and all T5 finite predicates are exact/evaluable. On infinite `E` closedness
is the dividing compactness assumption for extension, repair and gluing;
maximality and maximal branching are not finite predicates even in the closed
class. Non-closed/cofinal conditions can destroy every finite witness, and
can be *masked* by finite windows (recorded as `boundary_artifact`).

## 5. Compactness assumptions, risks and non-claims

- **Boolean compactness.** The finite-witness theorems require closed
  `C,T` in `2^E`. Closure = finitary Boolean definability; for arbitrary `E`
  compactness uses BPI/Tychonoff. Countable examples are ZF-safe.
- **Local state compactness.** The general T4 criterion is compact Hausdorff
  local state + closed finitary constraints; non-compact local state
  (`N`-valued decrement, open constraints, unbounded operators) escapes even
  when `E` is small. This lab keeps binary local states; its escapes are
  non-closed/cofinal, not non-compact local-state, and the T4 non-compact
  controls are cited, not recomputed `[P→]`.
- **Sharpness.** For closed classes the finite-witness criteria hold for
  arbitrary infinite survivors, damage and covers; the examples show each
  escape needs non-closedness (`P_fin(N)`, `P_fin(N)∪{N}`). They do not show
  that every non-closed family lacks finite witnesses; only that closure is a
  sufficient, non-necessary condition and the displayed cofinal families fail.
- **Branching ambiguity.** T5's `B_C(h)` counts maximal configurations above
  `h`; it can be false when local/incompatible finite extensions exist
  (`P_fin(N)`). Do not conflate these notions.
- **No novelty claim.** Compactness/FIP, finitary CSP, Zorn maximal
  extensions, event structures, T5 finite predicates and R6 window/symbolic
  discipline are prior. The candidate contribution is the exact
  infinite/cofinal predicate boundary, FW-CONT/REPAIR/GLUE criteria, and the
  exact `P_fin(N)` vs `P_fin(N)∪{N}` dichotomy with independent checks.
- **Residual risks.** Infinite claims are symbolic plus exact windows, not
  machine-checked; no Lean; finite windows can mask cofinal obstructions and
  are flagged; non-closed finite-witness characterization, maximality
  certification, operator-valued unbounded sections and open-ended
  generativity remain open. No physical/quantum-gravity/dimensional/agency
  claim.

## 6. Evidence ledger and local validation

**Primary source read this pass `[P]`.**
- R. Cowen, *A compactness theorem for infinite constraint satisfaction*,
  Reports on Mathematical Logic 32 (1998), 97–107,
  <https://rml.tcs.uj.edu.pl/rml-32/cowen.pdf>. Fetched/checked: Theorem 3.1
  p. 99 (CCT for finitary `R_i` over finite domains); Theorem 3.2 p. 99
  (constraint formulas); Theorem 3.4 p. 100 (`BPI ⇒ CCT` in ZF); Theorem 3.5
  p. 101 (`CCT ⇒ BPI` in ZF, already for binary/3-valued or ternary/2-valued
  relations); p. 99 states ZF-equivalence with BPI.

**Prior internal evidence reused `[P→]` (not re-fetched).**
- Wave-3 T4 Theorems 1–2: topological FWP criterion and existence of maximal
  extensions in closed finitary non-hereditary configuration families;
  non-compact local-state counterexamples 3.1–3.9.
- Wave-4 T5: finite history presheaf Definitions 1.1–1.4, Proposition 1,
  Examples A–D, separation table, finite-witness boundary §5.
- Wave-3 R6: finite-window/symbolic separation discipline and `P_fin_N`
  cofinal control.

**Local validation `[E,H]`.** Producer
`r13_cofinal_dynamic.py` wrote `results.json` (SHA-256
`608f591d64f240547c4d9bbdd3b4753c58e11ef9278b3c1ec05d2b185c15d29f`,
56K); all 13 `independent_checks` true (Examples A/B/D, parity joins,
non-hereditary, finite at-most-one, P_fin windows, P_fin+top repair escape,
at-most-one finite-subtheory audit, non-hereditary clause equivalence,
closed repair singleton witness, non-closed witness patterns). Independent
`tests/test_r13_cofinal_dynamic.py` has 12 unittest methods, all passing
(recomputes finite models, parity `J_r/L_r`, repair, windows and symbolic
identities without importing producer code). No other files edited; no commit.

*End of note.*
