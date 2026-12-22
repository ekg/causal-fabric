# Round-14 lane B4 — `cybernetic` (exact closure-based cybernetic criteria)

Owner: `round14-cybernetic`. Round: `14`. Lane directory:
`experiments/round14_cybernetic/`. Owned test file:
`tests/test_round14_cybernetic.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round14_cybernetic.run_all
python3 -m pytest -q tests/test_round14_cybernetic.py
```

**Evidence type.** Exact integer / Boolean / finite-set / multiset arithmetic and
SHA-256 over deterministic ASCII JSON. No floating point, RNG, wall clock or
unordered-iteration dependence. Every search declares finite caps; a bounded
finite check is never presented as an asymptotic theorem. Status labels:
`proved`, `independently reproduced`, `numerically supported`, `conjectural`,
`refuted`. No biological-agency, actual-life, physical-constant or
completed-theory claim is made. "Organization", "self-maintenance", "repair",
"recruitment" and "reproduction" are operational terms under the declared
finite definitions and caps.

Status/evidence separation used throughout:
- **proved** — definitional or inductive argument given in these notes, plus an
  exact finite certificate on the declared instances;
- **finite-checked** — exact exhaustive evaluation inside a declared finite cap
  (recorded with cap values; never extrapolated beyond the cap);
- **conjectural** — explicitly open question (e.g. whether a larger declared
  organization class yields `MAINTAIN=true` on the panel).

## 0. Canonical conventions

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- Ring: cell `i` is bit `i`, cell 0 leftmost; neighbours `(i-1) mod N`,
  `(i+1) mod N`. Open line: cells `0..n-1`, zero padding outside.
- Shift `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right for `s > 0`).
- Pure-shift background: minimal period `p` word `w` with `F_R(w)=shift_s(w)`;
  temporal period `L = p/gcd(p,s)`; row `B_t[i] = w[(i - s t) mod p]`.
  Report `shift_s_raw` and signed representative separately.
- Defect: `D_t = X_t XOR B_t` relative to the declared background phase.
- Observed defect runs: maximal contiguous runs of `D_t` on the ring (all-ones
  row = one run starting at 0); used only as the declared decoding of panel
  product species.

## 1. Formal definitions (machine-readable in `results.json["closure_semantics"]`)

### 1.1 Finite closure language and closure-kind predicates

A declared finite closure model has `initial_species`, `registry`, `widths`,
`reactions` (`{id, reactants, kind, products?, witness?}` with kind in
`resolved | unresolved | foreign | cap_escape`), `required_structures`,
`required_reactions` and caps `max_species, max_width, max_products, max_rounds`.

One round evaluates all active reactions (all reactants present in the current
species set), classifies each outcome into the declared vocabulary
`annihilation, resolved_known, emergent_resolved, unresolved, foreign,
cap_escape`, and adds new registered species inside caps. Rules are atomic: an
outcome containing any foreign or cap-escaping product is excluded as a whole
with a recorded witness. The iteration is synchronous and inflationary
(`S ⊆ Phi(S)`).

Closure-kind base predicates:
- `NONEMPTY`: initial algebraic species vocabulary is nonempty.
- `FIX`: a round adding no new species occurs within `max_rounds` (a *capped*
  fixed point; does **not** by itself certify global closure).
- `ESC`: at least one `foreign` or `cap_escape` outcome occurs in any round,
  including a capped fixed round. This makes the crucial separation: a
  width/species-truncated fixed point has `FIX=true` and `ESC=true`, hence
  `FIN=false`.
- `UNRESOLVED`: at least one declared `unresolved` outcome occurs.
- `FIN`: `FIX ∧ ¬ESC ∧ ¬UNRESOLVED` (certified finite closure inside caps).
- `ALG`: required structures are nonempty, all in the final species, each
  produced by a declared internal resolved reaction whose reactants are in the
  final species, and the required reactions are product-closed on the final
  species. ALG admits declared self-loop/nucleation reactions; it is a weak
  algebraic self-generation notion (no RAF/autocatalytic strength is claimed).
  By definition `ALG → NONEMPTY`.

### 1.2 Dynamical and organizational base predicates

- `REAL`: the declared required reaction has a verified exact one-step spatial
  realization: declared reactant placements reconstruct `D_0` exactly
  (non-overlapping), declared product placements reconstruct `D_1` exactly
  (non-overlapping), product multiset is nonempty, every product species is in
  the declared algebraic vocabulary, and every required structure is covered by
  the verified realization (as reactant or product).
- `PERSIST`: every exact observation `t = 0..horizon` stays in the declared
  organization class. Classes implemented exactly: `exact_row_equals`,
  `defect_count_equals`, `defect_count_at_most`, `defect_count_in_set`,
  `defect_in_window`. An optional exact finite-state cycle certificate
  (`(state, t mod L)` orbit closure) separately records all-time persistence
  inside the class.
- `PERTURB_RECOVER`: nonempty declared perturbation set; each perturbation
  witness is exactly `initial_row XOR declared cells`; there exists
  `t ∈ [1, recover_T]` with the trajectory in the declared class at all times
  `t..recover_horizon`.
- `REPAIR`: nonempty declared damage set; same exact recovery check against the
  declared `repair_target_class`.
- `RECRUIT`: nonempty declared requirements. Two exact modes: (a) spatial CA
  trajectory from `initial_row XOR exogenous cells` enters and stays in the
  class; (b) exact multiset accounting: a declared uptake reaction consumes at
  least one declared exogenous resource, uses only declared internal/environment
  species, and net-produces the required component. Empty requirement sets are
  false, never vacuously true.
- `REPRODUCE`: declared finite copy trace with marks, viability
  (`alive` and declared required structure multiset present) and lineage;
  requires a single viable parent at `t=0`, at least `min_viable_copies` viable
  descendants with lineage at some `t1 ≥ 1`, an allowed mark change from parent
  to a descendant, and a later viable descendant inheriting the variant mark.
  Plain ECA panel trajectories declare no heritable mark channel
  (`allowed_variation = {}`), so `REPRODUCE=false` there by explicit
  declaration.

### 1.3 Derived organizational/closure predicates

- `VACUOUS = ¬NONEMPTY ∧ ¬REAL`
- `ALG_ONLY = NONEMPTY ∧ ¬(REAL ∧ PERSIST)`
- `DYNAMICAL_CLOSED = REAL ∧ PERSIST`
- `ORG_UNIT = ALG ∧ REAL`
- `SELF_MAINTAINING = PERSIST ∧ PERTURB_RECOVER ∧ REPAIR`
- `MAINTAIN = PERSIST ∧ ALG ∧ REAL ∧ PERTURB_RECOVER ∧ REPAIR`
- `ORG_CLOSURE = FIN ∧ MAINTAIN`
- `RECRUIT_MAINTAINED = MAINTAIN ∧ RECRUIT`
- `REPRODUCE_MAINTAINED = MAINTAIN ∧ REPRODUCE`

## 2. Truth table and implication structure

`core.truth_table()` enumerates all `2^12 = 4096` assignments of the 12 base
predicates, filters by the four definitional axioms
`FIN → FIX`, `FIN → ¬ESC`, `FIN → ¬UNRESOLVED`, `ALG → NONEMPTY`
(leaving `1728` models), and decides all `21 × 20 = 420` ordered implications
over the 21 atoms (12 base + 9 derived).

Exact result: **54 valid implications** and **366 non-implications** with an
explicit countermodel. The valid implications are exactly the definitional ones
(e.g. `MAINTAIN → ALG/REAL/PERSIST/PERTURB_RECOVER/REPAIR`;
`ORG_CLOSURE → FIN/MAINTAIN`; `ORG_UNIT → ALG/REAL`;
`RECRUIT_MAINTAINED → RECRUIT/MAINTAIN`;
`REPRODUCE_MAINTAINED → REPRODUCE/MAINTAIN`; `FIN → FIX`). No non-definitional
base-to-base implication is valid in the free Boolean semantics.

The operational content is added by the concrete finite model suite
(27 models) and the obstruction certificates. All 27 concrete model predicate
vectors satisfy the four axioms (0 failures). The 50-entry headline ledger
(14 valid, 36 invalid) is checked against the concrete vectors: **36/36 invalid
entries have at least one concrete finite witness** and **0/14 valid entries
have a concrete violation**. Single-atom ledger entries agree with the pure
truth table.

## 3. Concrete model suite (exact finite models)

Built in `criteria.concrete_models()` (27 models) from own code:
- CA models (exact ECA ring evolution + exact finite-state cycle analysis):
  `o1_rule0_alg_not_real`, `o2_rule90_real_not_alg`,
  `o3_rule184_org_unit_not_maintain`, `persist_no_alg_rule204`,
  five Rule-232 all-ones organization models (`rule232_baseline_maintain`,
  `rule232_maintain_not_fin`, `rule232_recover_no_repair`,
  `rule232_repair_no_recover`, `rule232_perturb_no_persist`), and 14 panel
  models (`panel_rule_*`).
- Exact symbolic/multiset models: `alg_not_fin_closure`,
  `width_truncated_grammar`, `recruit_only_chemistry`,
  `reproduction_with_variation`.

Key rule-232 exact facts verified inside caps: all-ones row is fixed under
Rule 232; a single zero heals in one step (`all-ones XOR bit7 -> all-ones`);
an adjacent pair of zeros is fixed (never heals); a pair-hole state with one
hole flipped heals in one step. These give the concrete separations
`PERTURB_RECOVER ⇏ REPAIR`, `REPAIR ⇏ PERTURB_RECOVER`,
`PERTURB_RECOVER/REPAIR ⇏ PERSIST`, `MAINTAIN ⇏ FIN` and
`MAINTAIN ⇏ RECRUIT/REPRODUCE`.

## 4. Obstruction theorems and exact certificates

### 4.1 O1 — `ALG ⊬ REAL` and `FIN ⊬ REAL` (proved)

Hypotheses: `H_ALG_REALIZATION` (finite product-closed self-generated language
with declared self-loop `X->X`), `H_SPATIAL_RULE` (declared exact CA annihilates
the structure). Witness: Rule 0, width 9, single `1` at cell 4. Closure flags
`NONEMPTY=FIX=FIN=ALG=true`; exact line step `000010000 -> 000000000`;
realization fails (`product_multiset=[]`, required structure not in products),
so `REAL=false`. Checks: 5/5 true.

### 4.2 O2 — `REAL ⊬ ALG` (and `REAL ⊬ PERTURB_RECOVER / MAINTAIN`) (proved)

Hypotheses: `H_EXACT_REALIZATION` (`X->2X` exact one-step witness on Rule 90,
cells 3 and 5 from cell 4), `H_MISSING_PRODUCER` (required `Z` in vocabulary
but no internal reaction produces it). Flags: `REAL=FIN=true`, `ALG=false`;
the same witness has `PERSIST=PERTURB_RECOVER=REPAIR=MAINTAIN=false`, so REAL
also does not imply PERTURB_RECOVER or MAINTAIN. Checks: 4/4 true.

### 4.3 O3 — `ORG_UNIT ∧ PERSIST ⊬ PERTURB_RECOVER / REPAIR / MAINTAIN` (proved)

Hypotheses: `H_ORG_UNIT`, `H_RIGID_PERSISTENCE` (exact cycle certificate),
`H_SINGLE_CELL_PERTURBATIONS`. Witness: Rule 184, pure-shift background `01`
(p=2, s=1, L=2), ring 12, seed = background row with center cell flipped.
Defect count is exactly 1 at every time; the phase-augmented orbit is a cycle
(transient 0, period 12) entirely inside the defect-count-1 class, so all-time
persistence is certified. `ALG=REAL=ORG_UNIT=PERSIST=true`, yet 0/4 declared
single-cell perturbations recover, 0/2 damages repair, 0/4 exogenous additions
recruit, and `MAINTAIN=false`. Checks: 10/10 true.

### 4.4 O4 — Finite closure / cardinality obstruction (proved + finite table)

Hypotheses: `H_STRICT_GROWTH` (elementary `E={"1"}`, ordered pair concatenation),
`H_FINITE_CAPS`, `H_UNIVERSAL_PERTURBATION_CAP`.
- Exact induction: `V_0={1}`, `V_{r+1}=V_r ∪ {uv : u,v ∈ V_r}` over a unary
  alphabet gives `V_r = {1^1..1^{2^r}}`, so `|V_r| = 2^r` and max width
  `2^r`. Table of exact values for `r=0..6`: species counts and widths
  `1,2,4,8,16,32,64`.
- Width cap 2: reaches `{1,11}` in one round; the next round adds nothing but
  counts 3 width-escaping ordered pairs, so `FIX=true`, `ESC=true`, `FIN=false`;
  the untruncated next step (width ≤ 4) would add `{111, 1111}`.
- Species cap 8: orbit `1,2,4,8` then a round whose 8 new products exceed the
  cap is recorded as a species-cap escape (1 round) with `FIX=true`, `ESC=true`,
  `FIN=false`, `final_count=8`.
- No cap, 6 rounds: 64 species after round 6, `FIX=false`, `FIN=false`
  (bounded hierarchy; 6 is a declared round cap).
- Perturbation set growth: ring single-cell perturbations = `N`, state space =
  `2^N`; table for N = 8, 12, 16, 32, 64 shows strict growth and exceeding a
  declared cap of 16.
Checks: 15/15 true.

### 4.5 O5 — Perturbation-universality obstruction (proved + exhaustive finite)

Hypotheses: `H_FINITE_DET` (`S` finite, `f:S→S` deterministic, no actuation),
`H_CLASS` (`A ⊆ S` nonempty), `H_UNIVERSAL_P` (`P = S\A`).

**Theorem.** Define `PR(f,A,P)` as: every `p ∈ P` eventually enters `A` and
remains there.
(i) `PR(f,A,P)` holds iff every cycle of `f` reachable from `P` is contained in
`A`.
(ii) Under universal perturbations `P = S\A`, `PR` holds iff every cycle of `f`
is contained in `A`.

*Proof.* In a finite deterministic system every trajectory enters a cycle. If a
reachable cycle is not contained in `A`, any state of that cycle that is outside
`A` never enters `A`, so `PR` fails. Conversely if every cycle reachable from
`P` is in `A`, every trajectory enters its cycle and stays in `A` after finite
time. For `P=S\A`, any cycle `C ⊄ A` contains a state outside `A` (in `P`), so
`PR` fails; if all cycles are in `A`, every state reaches `A` and stays. ∎

Exact exhaustive check: all deterministic maps for `|S| = 1,2,3,4`
(1+4+27+256 = 288 maps), all nonempty `A` (4042 map-A universal checks) and all
`P ⊆ S` (63002 map-A-P checks) reproduce the criterion with **0 mismatches**.
Bounded scope: `|S| ≤ 4` is a finite confirmation of the general proof.

CA ring-8 instances (exact full function graphs, 256 states):
- Rule 184, `A = weight 1` (8 states): 15 cycles total, 14 disjoint from `A`;
  universal perturbation recovery **false**; all 248 perturbations are trap
  states (weight conservation).
- Rule 255, `A = {all-ones}`: 1 cycle (the fixed point `all-ones`) contained in
  `A`; universal recovery **true** — a positive instance: universality does not
  forbid restoration when `A` contains all recurrent classes (absorbing class).
- Rule 0, `A = {all-ones}`: unique cycle `all-zeros` disjoint from `A`; 255
  traps; universal recovery **false**.
Checks: 6/6 true.

### 4.6 O6 — Conservation / count-monotonicity obstruction (proved)

Hypotheses: `H_CONSERVED_QUANTITY`, `H_MONOTONE_QUANTITY`,
`H_CONSERVED_CHARGE`, `H_ADDITIVE_MASS`.

**Theorem.** (a) If `Q(f(x))=Q(x)` on finite `S` and `A ⊆ {Q=q*}`, then any
state `p` with `Q(p)≠q*` never enters `A` under any horizon. If
`Q(f(x)) ≥ Q(x)` and `A ⊆ {Q ≤ c}`, any `p` with `Q(p) > c` never enters `A`.
(b) In a charge-conserving mod-`p` reaction, `m` copies of a single species of
charge `q` can produce `n > m` copies only if `(n-m)q ≡ 0 (mod p)`. (c) Under a
positive additive mass, a single-copy multiset cannot become a larger
multiplicity in a mass-balanced rule without external resource.

Exact certificates:
- Rule 184 identity `f(l,c,h)-c = l - l*c + c*h - c` verified on all 8 triples
  (0 failures). Telescoping on a ring: `Σ l = Σ c`, `Σ ch = Σ lc` (index
  shift), so `Σ f = Σ c`. Verified on every ring state for `N=1..8` and
  `N=12` (4606 states, 0 failures).
- Consequence on ring 12: all 4084 states with weight ≠ 1 never enter the
  weight-1 class; 0/12 single-cell flips and 0/12 exogenous-particle additions
  reach weight 1; all 36 single-particle ring states for `N=1..8` stay
  single-particle (1→2 copy reproduction impossible).
- Sharpness: Rule 90 escapes particle-number conservation; own line-9 scan over
  all 256 rules finds exactly 16 rules mapping a single `1` at cell 4 to two
  `1`s at cells 3 and 5 (Rule 90 among them).
- Modular charge table for `p ∈ {2,4,7,14}`, `m ∈ {1,2}`, `n ∈ {m+1..3}`:
  `p=14, m=1, n=2` allows only `q=0`; `p=14, m=1, n=3` allows `{0,7}`;
  all other listed cases only `0`.
- Additive mass: 15 unique multisets over `{X,R}` of size ≤4; all pairs of
  equal mass enumerated (55 mass-balanced pairs); the number of mass-balanced
  single-copy to multiplicity-≥2 transitions is **0**. Sharpness: the resource
  rule `(X,R)->(X,X)` is mass-balanced (2=2) and reaches `{X,X}` from `{X,R}`.
- Monotone quantities: Rule 0 weight nonincreasing and Rule 255 weight
  nondecreasing on all 256 ring-8 states (0 failures). Witness: Rule 255,
  `A = {weight ≤ 7}`, `p = all-ones` (weight 8) stays weight 8 forever and never
  enters `A`.
Checks: 11/11 true.

### 4.7 O7 — Compactness / identifiability gaps (proved + exact finite)

Hypotheses: `H_FINITE_PROBE`, `H_FINITE_HORIZON`, `H_OBSERVABLE_QUOTIENT`.
- **Rule-probe aliasing.** On ring 4, the probe set of Hamming weight ≤ 1
  (5 states) partitions the 256 ECA rules into 16 signatures of size 16; an
  alias witness is rules `0` and `8`, which agree on all probe states and differ
  at `1100` (`0000` vs `1000`). Weight ≤ 2 (11 states) gives 128 signatures of
  size 2; alias witness rules `0` and `128` differ at `1110` (`0000` vs
  `0100`). Exact finite statement about declared probes; no minimum-probe claim.
- **Horizon gap.** Rule 184, ring 16, particle at cell 0, class "defect inside
  window `[0,8)`": class trace is `1×8, 0×5`; `PERSIST` at horizon 7 is true
  and at horizon 8 is false. Contrast: the un-windowed single-particle class has
  a certified all-time cycle (transient 0, period 16, all weight 1). Finite
  prefixes do not certify unbounded persistence; exact recurrence certificates do.
- **Non-congruent observable.** Rule 110, ring 6, observable = Hamming weight:
  weights 2, 3 and 4 are non-congruent; witness states `110000` and `101000` both
  have weight 2 but map to weights 3 and 4. Rule 184 weight is a congruence
  (weight is conserved). Hence an observable-only simulator cannot reproduce the
  exact observable trajectory without hidden state/memory.
Checks: 9/9 true.

## 5. Gauge / representation flip witnesses

All seven witnesses verify (`results.json["gauges"]`):

| gauge | same underlying object? | declared choices | flipped predicate | exact witness |
|---|---|---|---|---|
| background | yes (Rule-184 alternating row) | background `01` (p=2,s=1) vs `0` | PERSIST under defect count 0: true vs false | defect counts `0×13` vs `6×13` |
| caps | yes (chain `s1->s2->s3`) | `max_rounds` 1 vs 3 | ALG/FIX/FIN: false/false/false vs true/true/true | final `{s1,s2}` vs `{s1,s2,s3}` |
| readout | yes (Rule-232 pair holes, bg `1`) | exact-row vs defect-count≤2 | PERSIST: false vs true | class traces `0×9` vs `1×9` |
| objective | yes (Rule-184 single particle) | retain ≤1 defect vs 0 defects | PERSIST: true vs false | defect count 1 forever |
| reflection | yes (mirror-conjugate systems) | Rule 184 vs mirror 226 | oriented readout "particle in right half at t=3": true vs false; single-particle persistence invariant true/true | positions `[9]` vs `[3]` |
| background phase | yes (phase shift) | alternating bg phase 0/1 | phase relation verified: `B_t = shift_{s t}(B_0)` | 5/5 phase checks |
| decomposition | yes (`A+B->X; X+X->X`) | required `X` atomic vs required `A,B` | ALG: true vs false | producers `X: r_join` vs `A,B: none` |

Reflection conjugacy was verified exactly on all 256 ring-8 states for 15 rules
(3840 checks, 0 failures): `reflect(F_R(x)) = F_{R'}(reflect(x))`, mirror map
`110↔124, 54↔54, 184↔226, 30↔86, 45↔101, 22↔22, 90↔90, 0↔0, 255↔255,
8↔64, 170↔240, 204↔204, 102↔60, 60↔102, 232↔232`.

Intrinsic vs gauge statement: exactly those predicates invariant under the
declared gauge actions (e.g. single-particle persistence count under
reflection, closure counts under species relabeling) are intrinsic in this lane;
background, caps, readout, objective, orientation and decomposition are
declared and can flip classification without changing the trajectory. No
readout-free or background-free organizational structure is claimed.

## 6. Sufficient conditions (proved + exact finite verification)

**Simulation/organization transfer.** Hypotheses `H_CLOSED_REFINEMENT`
(`R ⊆ S` finite, `f(R) ⊆ R`, `g(x)=f(x)` on `R`) and `H_EXACT_INJECTION`
(perturbation/damage injections agree on `R`). If `g=f` on closed `R`, then by
induction `g^t(x)=f^t(x)` for all `x ∈ R, t ≥ 0`; therefore every
observation-based predicate (`PERSIST`, `PERTURB_RECOVER`, `REPAIR`) computed
from target and compiled simulator trajectories is identical. Exact checks:
- compiled vs naive step equality on all 256 states for 15 rules ring 8:
  3840 single-step checks, 0 failures;
- 4-step trajectories: 3840 checks, 0 failures;
- closed subset `R` = Rule-184 12-state orbit, 24 steps: 288 checks, 0 failures;
- organization transfer on Rule-232 baseline reachable/declared states: 27
  checks, 0 failures.

**Reproduction sufficiency.** Hypotheses `H_COPY_TRACE`: single viable parent
at `t=0`, at least `min_viable_copies` viable descendants with lineage, an
allowed mark variation introduced by a descendant, and a later viable descendant
inheriting the variant mark. Then `REPRODUCE=true` (definition). Exhaustive
finite trace family: 448 traces (parent + two children + optional grandchild,
marks `m0/m1`, alive/non-alive, viable/non-viable structures). With allowed
variation `m0→m1` and `m1→m1`: 14 traces reproduce true, **0** sufficiency
violations, **0** necessity violations (`reproduce ⇒ ≥2 viable descendants`);
with an empty variation channel: 0/448 reproduce true. Concrete negative traces
(mere duplication, variation not inherited, nonviable offspring) all false.
Copy of an organization with identical declared closure/class/event fields has
an identical predicate vector.

## 7. Panel classification (exact finite, declared caps)

Panel: required `110,54,184,30,45,22,90,0,255`; controls
`8,170,204,102,60` (14 rules). Caps: ring width = least multiple of background
period ≥ 12 (so `110: N=14`, `54: N=16`, others `N=12`), horizon 32, recover/
repair/recruit `T=8` and horizon 32, cycle cap 100000, elementary defect words
length ≤ 2, grammar width 4 / 2 rounds, perturbation offsets `[-2,-1,1,2]`,
recruitment offsets `[-3,-2,2,3]`, `min_viable_copies=2`.

Declared models per rule: background verified pure shift; seed = background row
at `t=0` XOR center cell; organization class = exact defect count 1 relative to
the exact background row; required structure `"1"`; required reaction = exact
one-step defect reaction (maximal defect-run decoding); algebraic closure =
syntactic concatenation grammar over own rule-active elementary defect words.

Exact results:

| rule | bg (p,s,L) | N | cycle (μ,λ) | all-time PERSIST | algebraic (final, width escapes) | classification |
|---:|---|---:|---|---|---|---|
| 110 | `00010011011111` (14,10,7) | 14 | (2,91) | no | 17, 265 | algebraic_only |
| 54 | `00010111` (8,5,8) | 16 | (11,40) | no | 17, 265 | algebraic_only |
| 184 | `01` (2,1,2) | 12 | (0,12) | **yes** | 17, 265 | dynamically_closed_no_maintenance |
| 30 | `0` (1,0,1) | 12 | (24,102) | no | 17, 265 | algebraic_only |
| 45 | `001` (3,0,1) | 12 | (132,18) | no | 17, 265 | algebraic_only |
| 22 | `0` (1,0,1) | 12 | (2,4) | no | 17, 265 | algebraic_only |
| 90 | `0` (1,0,1) | 12 | (2,4) | no | 17, 265 | algebraic_only |
| 0 | `0` (1,0,1) | 12 | (1,1) | no | 0, 0 | vacuous |
| 255 | `1` (1,0,1) | 12 | (1,1) | no | 0, 0 | vacuous |
| 8 | `0` (1,0,1) | 12 | (1,1) | no | 2, 3 | algebraic_only |
| 170 | `0` (1,0,1) | 12 | (0,12) | **yes** | 17, 265 | dynamically_closed_no_maintenance |
| 204 | `0` (1,0,1) | 12 | (0,1) | **yes** | 17, 265 | dynamically_closed_no_maintenance |
| 102 | `0` (1,0,1) | 12 | (4,12) | no | 17, 265 | algebraic_only |
| 60 | `0` (1,0,1) | 12 | (4,12) | no | 17, 265 | algebraic_only |

Category counts: `vacuous 2`, `algebraic_only 9`,
`dynamically_closed_no_maintenance 3`, `organizational_self_maintaining 0`.
Every panel model fails `PERTURB_RECOVER`, `REPAIR` and `RECRUIT` under the
declared single-defect class; `REPRODUCE=false` everywhere (no declared
heritable mark channel). `REAL` is true for every active rule whose one-step
defect run is a nonempty in-vocabulary word, and false for `0, 255` (empty
product) and control `8` (single defect dies at `t=1`).

Comparison with Stage-A panel-org (read-only data, hashes in §8):
- Category agreement: **11/13** comparable rules. Differences: rule `110`
  (Stage-A `unresolved_non_closure` vs our `algebraic_only`) and rule `54`
  (Stage-A `dynamically_closed_no_maintenance` vs our `algebraic_only`). Both
  differences are declared class/cap differences: our uniform class uses exact
  defect count 1 on rings 14/16 and a horizon-32 seed trajectory, while Stage-A
  uses multi-defect/multi-wall interface species on rings 128-140 with its own
  dynamic-closure criteria. They are not contradictions.
- Algebraic grammar counts agreement: **13/13** prior rules (17 final species
  and 265 width-cap escape pairs for active rules; 0/0 for `0,255`), an
  independent reproduction of the Stage-A syntactic closure counts.

## 8. Provenance (read-only Stage-A data, SHA-256 recomputed at run time)

| path | bytes | SHA-256 |
|---|---:|---|
| `experiments/round14_org_formalism/data/results.json` | 282298 | `edaf863b784c7882c29d16301b796f6dc95d8cca66166deea81d500d809b27ba` |
| `experiments/round14_org_discovery/data/results.json` | 1074445 | `40b794eec22c738baaf4f1acb8478551e3b570ec7a7a65058e2e35f78ff8cef8` |
| `experiments/round14_panel_org/data/results.json` | 251713 | `d35c09c2414cd69cc06b5a1902a1f81caf765277d2df80d0dbb287b71c02eec9` |
| `experiments/round14_bench/data/results.json` | 1199029 | `8b643ade2c956e3d2352237729cda76a07f14dc8bca6df87a98f0cda748f4aed` |
| `experiments/round14_competitive_org/data/results.json` | 79064 | `6a30a34454435345f4255617487938903426d60022b34f654f01466003e8808a` |
| `experiments/round13_cybernetics/data/results.json` | 79921 | `8b1d683e34e578ebe706730feeb7e49f039bf62578f3b148a5db38d2fb27009c` |
| `sources/round14_claims.tsv` | 40011 | `2ff0c9b3407c7e168481a68b22b7895e10e0b0a7c7a30c789af626a9e7eb8284` |
| `sources/round14_findings.md` | 47086 | `5350c0a86903cd88e4c45e4b63e384232b63eb9ddc1734661f3f16dce35c6e1d` |
| `sources/round14_sources.md` | 102895 | `d683fc972c13bfbd002165a4d70fbb2f3b4cdaac9206949f0910430fc30eeb78` |

Prior vocabulary alignment: our base predicates extend A1's seven
(`PERSIST, ALG, REAL, PERTURB_RECOVER, REPAIR, RECRUIT, REPRODUCE`) with the
closure-kind predicates `NONEMPTY, FIX, ESC, UNRESOLVED, FIN`. The four
definitional axioms are consistent with A1's semantic statements. A1's
truth-table classification of 128 models / 8 valid implications is read as data
and not modified.

## 9. Checks, deterministic re-run, caps, and limitations

- Global check suite: **30 checks, 30 passed, 0 failures** (truth-table
  consistency, concrete axioms, headline coverage, 7/7 obstruction check groups,
  7/7 gauge flips, sufficient conditions, panel background/classification
  checks, provenance hashing).
- Exact counts: 27 concrete models; 1728 constrained truth-table models; 4096
  unconstrained; 420 ordered implications; 54 valid / 366 non-implications;
  50 headline entries, 36/36 invalid covered, 0 valid violations; 63002
  exhaustive map-A-P checks with 0 mismatches; 4606 Rule-184 ring states
  conservation-checked; 448 reproduction traces; 3840 reflection conjugacy
  checks; 3840+3840+288+27 simulation-transfer checks.
- Deterministic re-run: `python3 -m experiments.round14_cybernetic.run_all`
  writes `data/results.json`; `manifest.json` records `results_sha256`,
  `results_bytes`, repo-relative `source_sha256`, caps and commands. The test
  suite recomputes `build_results()` and asserts byte/SHA equality with the
  committed JSON and manifest hashes.
- Caps are in `manifest.json["parameters"]` and `results.json["caps"]`.

Limitations:
- All concrete predicate values are exact for the declared finite models and
  caps; bounded scans do not prove asymptotic/unbounded claims.
- The panel test's uniform single-defect class does not represent Stage-A
  multi-wall/multi-defect organizations; classification differences for rules
  54/110 are explicitly attributed to declared class/caps, not refutations.
- The algebraic vocabulary is a declared syntactic concatenation grammar; it is
  not a spatial-realizability or complexity claim.
- `ALG` admits declared self-loop/nucleation reactions; stronger RAF or
  autocatalytic definitions must be declared separately.
- Positive `RECRUIT` and `REPRODUCE` witnesses are abstract exact models/traces;
  in plain ECA panel trajectories no heritable mark channel is declared and
  `RECRUIT` is tested only through the declared exogenous-defect class-entry
  protocol.
- The perturbation-universality theorem assumes no actuation; with actuation the
  allowed interventions must be declared.
- No biological-agency, life, physical-constant or completed-theory claim.

Next step: hand O1-O7 certificates, the 12-predicate truth table and the seven
gauge witnesses to Stage-C adversarial lanes; test a larger declared
multi-defect class (e.g. Rule-54 interface organizations or a Rule-110 glider
class) on a larger ring to see whether the panel classification moves while the
obstruction theorems remain intact.
