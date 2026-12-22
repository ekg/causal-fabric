# Round-9 lane: natural subsystem boundaries (`round9-renorm-natural-boundaries`)

Status labels used below: **proved** (exact finite proof/check within the
declared bounds, or structural proof stated here), **independently replicated**
(exact recomputation of baseline conventions), **numerically supported**
(bounded scan evidence only, no asymptotic claim), **conjectural**, **refuted**.
All arithmetic is exact integer/Fraction; there is no floating point in any
decision, cost, rank, or envelope computation.

## 1. Exact model and declared conventions

* ECA rule convention: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* Primary model: a finite open chain of `N` cells (`1 <= N <= 8`) with declared
  free exterior boundary streams `u_L(t), u_R(t)`. A contiguous region (block)
  of width `w` has state `x in {0,1}^w` (all `2^w` initial rows), input alphabet
  `u=(u_L,u_R) in {0,1}^2` (encoded as integer `u_L + 2*u_R`), simultaneous
  local update
  `x_{t+1,i} = f_R(left_i, x_{t,i}, right_i)`
  with `left_0=u_L`, `right_{w-1}=u_R` and interior neighbours from the current
  row. Observable output is the current boundary pair
  `y(x) = (x_0, x_{w-1})` for `w >= 2` and `(x_0,)` for `w = 1`. Horizon `T`
  observations are `y_0,...,y_T` for `T` transition steps (`T in {0,1,2,3}`).
  This matches the additive baseline output convention in
  `experiments/round9_coord_horizon/core.py`.
* Two initial states are `h`-equivalent iff they have the same current output
  and, for all four input words, their next raw states are `(h-1)`-equivalent.
  `q_T(w)` is the number of `T`-equivalence classes, computed by exact iterated
  partition refinement over all `2^w` states.
* A spatial partition is an ordered contiguous composition
  `P = (w_1,...,w_k)` with `sum w_i = N`. All `2^(N-1)` partitions are
  enumerated for `N <= 8`. Scanned rules: additive `{0,60,90,102,150,170,204}`
  (7 rules) and nonlinear `{22,30,45,54,110,184}` (6 rules), horizons
  `{0,1,2,3}`: 13 rules x 4 horizons x 8 widths = 416 configurations and
  `13 * 4 * 255 = 13260` exact partition evaluations (`data/results.json`
  `scan` section).
* Ring formalisation (used only for a translation-gauge witness): a cyclic
  partition of `N` cells into `k >= 2` arcs has the same per-arc transducers,
  zero external interface and `interface_bits_per_step = 2k`. A single closed
  ring arc has no boundary ports at all and is intentionally not used as a
  natural-boundary optimum.

## 2. Cost vector (never silently collapsed)

For `P=(w_1,...,w_k)` with `q_i=q_T(w_i)`, `r_i=ceil(log2 q_i)`,
`out_i = 1` if `w_i=1` else `2`:

| field | definition |
|---|---|
| `state_bits` | `sum_i r_i` persistent minimal state bits |
| `state_count_sum` | `sum_i q_i` |
| `transition_entries` | `4 * sum_i q_i` (four input words per state) |
| `output_entries` | `sum_i q_i * out_i` |
| `program_bits` | `sum_i q_i * (4*r_i + out_i)` (declared per-state input entries storing next-state index plus output register) |
| `interface_bits_per_step` | `2*(k-1)` directed nearest-neighbour bits/step across internal cuts |
| `external_interface_bits_per_step` | `2` global end stream bits/step (constant across partitions; excluded from objective) |
| `clock_bits_shared` | `0` (one synchronous global clock declared external) |
| `clock_bits_per_region` | `k` (declared alternative per-region clocks, reported separately) |
| `encoder_bits_canonical` | `0` (canonical binary state labels) |
| `encoder_bits_noncanonical_map` | `sum_i q_i*r_i` (declared alternative arbitrary label lookup encoder, reported separately) |

Declared scalar objective for weight studies:
`J_c(P; beta) = component_c(P) + beta * interface_bits_per_step(P)` with
`component_c in {state_bits, transition_entries, program_bits}`, internal
component weight fixed to 1 and rational `beta >= 0`. `beta` is the declared
interface weight ratio; changing the objective or `beta` is part of the
identifiability question, not a nuisance parameter.

## 3. Exact minimal boundary transducers (proved finite + cross-check)

* `q_T(w)` is exact from deterministic Mealy partition refinement; for all
  additive scanned rules, `w=1..8`, `T=0..3` (224 checks) it equals
  `2^{r(w,T)}` with the exact GF(2) observability-rank formula of
  `experiments/round9_coord_horizon/core.py`; **0 failures**. This is an
  independent exact recomputation of the additive baseline form.
* Nonlinear rules produce non-powers-of-two exact quotients and cannot be
  replaced by a GF(2) rank count: e.g. `q_1(4)=12` (Rule 30, Rule 45,
  Rule 110), `q_1(3)=7` and `q_2(5)=20` (Rule 184), `q_2(6)=35` (Rule 110),
  `q_1(5)=12` (Rule 30), `q_2(5)=28` (Rule 30). `state_bits=ceil(log2 q)`
  accordingly; table entries are `4*q`, not `4*2^{state_bits}`.

## 4. State-bit subadditivity and componentwise no-cut dominance (proved)

**Theorem (state-bit subadditivity / no-cut dominance).** For any rule, any
horizon `T`, and all `w_1,w_2 >= 1`:
`state_bits(w_1+w_2) <= state_bits(w_1) + state_bits(w_2)`.
Consequently for every partition `P` of `N`,
`state_bits(P) >= state_bits((N,))` and `interface_bits_per_step(P) >= 0` with
strict interface inequality when `k>1`. Therefore `J_state(P; beta)` is
minimized by the one-region partition `(N,)` for all `beta >= 0`, uniquely for
`beta > 0`.

*Proof.* Knowing the exact `T`-horizon behavior class of each sub-block gives a
product predictor with `q_T(w_1) * q_T(w_2)` states for the glued block; hence
`q_T(w_1+w_2) <= q_T(w_1) q_T(w_2)` and taking `ceil(log2)` gives the bit
bound. Induction over blocks gives `state_bits(P) >= state_bits((N,))`.

Exact finite verification: `1456` subadditivity checks and `13260` partition
dominance checks, **0 failures**; `12844` `beta>0` uniqueness checks, **0
failures**. At `beta=0` the interface is free and gauge appears: **159 / 416**
configurations have more than one state-objective minimizer (all are tied at
the same state bits; e.g. Rule 0 `N=2,T=0`: `(2)` and `(1,1)`). **Negative
result:** a natural-boundary criterion based only on minimal internal state
bits plus interface bits is vacuous — it always selects no cut. Nontrivial
natural boundaries require table/program costs, constrained interfaces or
additional constraints.

## 5. Compose -> minimize algebra (proved finite)

For two adjacent blocks, gluing their exact `h`-horizon behavior-class machines
with internal boundary feedback and minimizing yields the exact direct block
quotient `q_T(w_1+w_2)`. Exact check over all 13 rules, `T=0..3`, all
`w_1+w_2 <= 8` (`1456` cases): **0 mismatches**
(`check.composition_minimize`). Strict product compression
`q_T(w_1+w_2) < q_T(w_1) q_T(w_2)` occurs in **1168** cases (e.g. Rule 90,
`T=1`, `w_1=w_2=4`: direct `q_1(8)=16 < q_1(4)^2=256`).
This verifies that the partition coarsening move in Section 7 is exactly the
declared `compose -> minimize` renormalization move for each merged pair.

## 6. Weight sensitivity and identifiability (proved exact envelopes)

The declared table objective `transition_entries + beta*interface` has exact
rational lower envelopes (`weight_identifiability.exact_envelopes`), computed
by evaluating all nonnegative pairwise line intersections and merging equal
minimizer-line sets. Selected certificates:

* **Rule 90, N=6, T=2, table objective**: `beta=0` tie (4 lines with base 48,
  slopes 4,6,8,10; 13 partitions); `0<beta<8`: unique `(2,2,2)`; `beta=8`: tie
  `(2,2,2)` and `(3,3)` at value 80; `8<beta<96`: unique `(3,3)`;
  `beta=96`: tie `(3,3)` and `(6)` at value 256; `beta>96`: unique `(6)`.
* **Rule 90, N=6, T=1, table objective**: `beta=0` tie; `0<beta<4`:
  `(2,2,2)`; `beta=4`: tie `(2,2,2)` and `(6)`; `beta>4`: `(6)`.
* **Rule 30, N=8, T=2, table objective**: `0<beta<8`: `(2,2,2,2)`;
  `beta=8`: tie with non-uniform `(2,3,3)` (3 permutations, base 80, slope 4);
  `8<beta<20`: `(2,3,3)`; `beta=20`: tie with `(8)` at value 160;
  `beta>20`: `(8)`.
* **Rule 184, N=8, T=2, table objective**: `0<beta<6`: `(2,2,2,2)`;
  `beta=6`: tie with `(8)` value 100; `beta>6`: `(8)`.
* **Rule 90, N=6, T=2, state objective**: `beta=0` tie among 32 partitions;
  `beta>0`: unique `(6)`.
* **Rule 90, N=6, T=2, program objective**: `0<=beta<10`: `(1,1,1,1,1,1)`;
  `beta=10`: four-way tie; `10<beta<52`: `(2,2,2)`; `beta=52`: tie with
  `(3,3)`; `52<beta<720`: `(3,3)`; `beta=720`: tie with `(6)`; `beta>720`:
  `(6)`.

**Component-choice non-identifiability (exact, same rule/N/T/beta=1):**
Rule 90, `N=6`, `T=2`, `beta=1`: state objective -> unique `(6)` (value 6);
table objective -> unique `(2,2,2)` (value 52); program objective -> unique
`(1,1,1,1,1,1)` (value 70). The "natural boundary" depends on the declared
cost component, not only on the microscopic dynamics.

Bounded exact grid scan (`beta in {0,1,2,4,8,16,32,64,128}`, 416
configurations): table objective has a unique minimizer at `beta=1` in 328
configs, multiple minimizers in 88, and includes no-cut as a minimizer in 253;
the argmin changes across the grid in 228 configs, and changes across the
positive grid alone in 163 configs. State objective is unique no-cut in all
416 configs at `beta=1`, has 0 positive-grid changes, and 159 grid changes due
solely to `beta=0` gauge ties. These are bounded exact scan facts, not
asymptotic claims.

## 7. Exact witnesses required by the lane

All witnesses are recomputed in `core.build_witnesses()` and stored in
`data/results.json.witnesses`.

1. **Trivial no-cut optimum (unique):** Rule 90, `N=8`, `T=1`, table objective
   `beta=1`: unique minimizer `(8)`, objective 64; no-cut cost vector has
   `state_bits=4`, `transition_entries=64`, `interface_bits_per_step=0`.
2. **Nontrivial boundary-aligned unique optima (table objective, `beta=1`):**
   * Rule 90, `N=6`, `T=1`: unique `(2,2,2)`, value 52;
   * Rule 150, `N=6`, `T=1`: unique `(2,2,2)`, value 52;
   * Rule 30, `N=8`, `T=2`: unique `(2,2,2,2)`, value 70;
   * Rule 110, `N=6`, `T=2`: unique `(2,2,2)`, value 52;
   * Rule 184, `N=8`, `T=2`: unique `(2,2,2,2)`, value 70.
3. **Degenerate / gauge freedom (exact):**
   * Rule 90, `N=6`, `T=2`, table objective `beta=8`: minimizers `(2,2,2)`
     and `(3,3)` both value 80 (see envelope in Section 6).
   * Rule 90, `N=6`, `T=2`, table objective `beta=0`: 13 minimizers tied at
     base 48; state objective `beta=0`: 32 minimizers tied at state bits 6.
   * Ring translation gauge: Rule 90, `N=6`, `T=1`, cyclic widths `(1,2,3)`:
     six distinct rotated cut sets `{0,1,3}`, `{0,2,5}`, `{0,3,4}`, `{1,2,4}`,
     `{1,4,5}`, `{2,3,5}` share the identical cost vector
     (`state_bits=6`, `state_count_sum=14`, `transition_entries=56`,
     `program_bits=162`, `interface_bits_per_step=6`, external 0).
4. **Greedy compose->minimize trap (exact):** Rule 90, `N=8`, `T=1`, table
   objective `beta=1`. Starting from the finest partition `(1,1,1,1,1,1,1,1)`,
   best-improvement coarsening follows
   `(1^8) -> (1^6,2) -> (1^4,2,2) -> (1,1,2,2,2) -> (2,2,2,2)`, terminal value
   70, while the global minimizer is no-cut `(8)` value 64 (gap 6). The
   terminal partition is a coarsening fixed point (no single merge reduces
   cost); there are 25 coarsening fixed points at `N=8`, 24 non-global, and 25
   strict stabilizers (no equal-cost merge). Repeated compose->minimize is
   therefore **not confluent**, and a local stabilizer need not be a global
   natural boundary.
   Bounded scan of all 52 `(rule,T)` configs at `N=8`, table objective
   `beta=1`: 11 configs trap greedy best-improvement away from the global
   minimizer (rules 60/90/102/150/170/22/54 at `T=1 or 2`, plus 30/45/110/184
   at `T=1`), and the summed non-global fixed-point count is 1190 (strict
   stabilizer counts range 1..57 per config).

## 8. Explicit negative / identifiability conclusions

* **No unique natural boundary from the microscopic dynamics alone.** The
  declared objective component, interface weight ratio, interface model and
  standalone-region cost assumption all change the argmin (Sections 4, 6, 7).
* **State-bit objective is vacuous.** Componentwise no-cut dominance makes
  only the trivial no-cut partition natural for `state_bits + beta*interface`.
* **Cost weights change the answer exactly.** E.g. Rule 90 `N=6,T=2` table
  objective moves from `(2,2,2)` to `(3,3)` to `(6)` at exact rational
  thresholds `beta=8` and `beta=96`; exact ties leave gauge freedom.
* **Symmetry leaves gauge freedom even with positive weights.** Ring rotation
  of an asymmetric cyclic partition gives distinct cut sets with identical
  cost vectors.
* **Cost model dependence.** Region transducers are standalone with free
  boundary streams; if a region is embedded in a constrained global orbit its
  minimal state count can be smaller. This lane's cost is a declared
  boundary-transducer cost, not a claim of globally minimal embedded state.
* **Greedy coarsening can fail.** Local compose->minimize fixed points can be
  non-global (24/25 non-global at the witness; 11/52 bounded scan configs have
  greedy traps).

## 9. Reproduction

```
python3 -m experiments.round9_renorm_natural_boundaries.run_all
python3 -m pytest tests/test_round9_renorm_natural_boundaries.py -q
```

`run_all.py` writes `data/results.json` and `manifest.json` with
`results_file="data/results.json"`, `results_sha256`, and repo-relative
`source_sha256` including `core.py`, `run_all.py`, `__init__.py`, `notes.md`,
`claims.tsv`, and the test file. The test recomputes the results and verifies
all committed hashes and manifest fields.

## 10. Files

* `experiments/round9_renorm_natural_boundaries/core.py` — exact model,
  Mealy quotient, cost vector, envelopes, coarsening analysis, witnesses.
* `experiments/round9_renorm_natural_boundaries/run_all.py` — deterministic
  runner and manifest generator.
* `experiments/round9_renorm_natural_boundaries/data/results.json` — exact
  machine-readable results, checks, envelopes, witnesses.
* `experiments/round9_renorm_natural_boundaries/claims.tsv` — lane claims with
  exact header and labels.
* `tests/test_round9_renorm_natural_boundaries.py` — independent assertions and
  committed-artifact/hash checks.
