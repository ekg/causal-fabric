# Wave-5 R6 audit — Repair closure, generativity, record bound, strict-interior correction, schema dependence

*Research-worker note, Wave 5. Strict 18-minute timebox. Read `DIRECTION.md`,
`COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/wave5/WAVE5_BRIEF.md`,
Wave-4 `SYNTHESIS_WAVE4.md` §9/§12, Wave-3 R4, Wave-2 T8 §3.3, and
`experiments/computation_as_spacetime/wave4/R6_repair_generativity/r6_repair_generativity.py`.
Only the R6 directory and this note were touched; no other lane; no commit.*

**Evidence labels.** **[C]** exact finite computation committed this pass
(`results.json`, `tests/test_r6_repair_generativity.py`); **[D]** definition,
derivation or audit argument here; **[W2]/[W3]/[W4]** inherited definition/result
from Wave 2/3/4 notes; **[A]** external anchor read as background only; **[OPEN]**.

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what organization is required for
   sustained, generative computation: persistence through damage and repair,
   generativity, and the line between maintenance and creation. R6 asks the finite
   operational question: on complete labelled causal fabrics (posets), do repair
   closure and generativity separate, what does exact restoration require of a
   surviving record, and how much do the answers depend on supplied schema,
   boundary and replacement variant?
2. **Alternatives and assumptions.** (a) Repair closure is *existential* (some
   future realization of the type exists) or *record-deterministic* (the surviving
   record determines the exact type). (b) Replacement is literal T8 D4
   (`B.support ⊆ ↑A.support`) or `strict_interior` (`B.interior ⊆ ↑A.interior`),
   correcting the common-lower-bound collapse. (c) Labels are uniform, binary, or
   distinct; schemas are supplied, not intrinsic. (d) The surviving record is the
   labelled causal past of the surviving support in the original fabric (so it can
   retain damaged causal ancestors). (e) No clock, foliation, metric or schedule;
   the carrier is a finite poset.
3. **What counts as advance / boundary / failure.** Advance: an executed, independently
   testable audit of the record bound, the T8 witness erratum, the strict-interior
   correction, and four-quadrant repair/generativity separation on exhaustive small
   fabrics and named controls. Boundary: exact repair + generativity absent on all
   `≤4`-event fabrics under the tested schema; record-deterministic exact repair
   coexists with generativity in no tested fabric; the record can include damaged
   ancestors. Failure: mistaking the bit-channel capacity audit for a constructed
   causal chain, or treating schema-dependent quadrant counts as intrinsic.
4. **Avoiding proxy progress.** The measure is not the test/theorem count. It is
   whether the finite claims that Wave 4 left `[O]` are now exact, reproducible, and
   qualified: the record bound's variable `n` is pinned down (`n` is chain index,
   `n+1 ≤ 2^r`), the printed T8 witness is corrected, the literal-to-strict edge
   collapse is exhibited, and the schema dependence is shown on one fixed fabric.
   Enumeration counts are evidence for these claims, not progress by themselves.
5. **Unresolved / redirection.** Whether record-deterministic exact repair can
   coexist with generativity at larger finite size is open. The record-includes-
   damaged-ancestors and boundary-damage omissions need a declared damage model.
   The record bound is audited on record channels, not yet realized as a
   `2^r`-stage poset chain; the conflict-fabric repair theorems (T7 Thm 3–5) remain
   R7's territory. Findings do not redirect the central question; they close the
   Wave-4 execution gap and sharpen the definitions.

## 1. Execution and fixes

`r6_repair_generativity.py` (stdlib only) now runs in ~0.65 s and writes
`results.json` (~416 KB). On first execution it **crashed twice**; both were
script bugs, not result changes:

1. `design_exact_under_masks` raised `IndexError` on the empty design set in the
   fixed-damage-channel exhaustive loop. Fixed: empty set is vacuously exact.
2. `code_repair` raised `UnboundLocalError` (`x` undefined) in the `records`
   dict comprehension. Fixed: key by the surviving record `rec`.

Audit then found an **enumeration bug** in the distinct-label regime: it took one
fixed labeling per unlabelled poset (`24` classes over `≤4` events) although distinct
labels make every label assignment a separate isomorphism class. Fixed to enumerate
all `n!` assignments; the regime now has `1,3,19,219` classes for `n=1..4`
(total **242**, equal to the labelled-poset counts), while uniform (`24`) and binary
(`233`) are unchanged. Also added `witness_parities` and `CG2_literal` to the
schema-dependence rows; no prior result field was removed.

Added `tests/test_r6_repair_generativity.py`: **13 unittest checks pass**, including
independent recomputation of the `N=2,3` exhaustive bound, the pairing proof for
all `N`, the T8 erasure, the fork conditions, the exhaustive regime counts, and a
subprocess live-run check that `results.json` equals the committed output.

## 2. Exact outputs `[C]`

### 2.1 Record bound `n ≤ 2^r - 1`

The script exhaustively checks all subsets `S ⊆ {0,1}^N` (`N=2,3,4`; `16, 256,
65536` subsets) required to be injective under deletion of **any** single coordinate
(`r = N-1` surviving record bits):

| `N` | `r` | max `|S|` | max stages | chain index `n` | `2^r-1` | tight | witness parity |
|---:|---:|---:|---:|---:|---:|---|---|
| 2 | 1 | 2 | 2 | 1 | 1 | yes | odd (`{01,10}`) |
| 3 | 2 | 4 | 4 | 3 | 3 | yes | even (`{000,011,101,110}`) |
| 4 | 3 | 8 | 8 | 7 | 7 | yes | odd parity coset |

Fixed-damage channel (`r` record bits + one sacrificial bit, `r=1,2,3`): exhaustive
max design size `2^r` (`2,4,8`), max stages `2^r`, chain index `2^r-1`; tight;
decoder deletes the sacrificial bit. Failure beyond the bound: for `r=1`, all `8` maps
from `3` stages to `2` records are enumerated and none is injective.

**Independent argument [D].** If two states differed in exactly coordinate `i`, then
deleting coordinate `i` would collide them; hence a design set for arbitrary
single-coordinate deletion is a binary code of length `N` with minimum Hamming
distance `≥2`. Pairing `x` with `x ⊕ e_i` gives at most one codeword per pair, so
`|S| ≤ 2^{N-1} = 2^r`; single-parity-check codes attain `2^r`. The same pigeonhole
gives the theorem's stage bound: a progressive chain of `n+1` pairwise distinct stage
types with a deterministic record of at most `2^r` values needs `n+1 ≤ 2^r`, i.e.
`n ≤ 2^r - 1`. This is the elementary binary Singleton bound at `d=2` (`[A]` Hanwen
Yao, *Bounds on Code Parameters*, Duke ECE 590, 16 Jan 2025, Theorem 1 and Example 1,
https://pfister.ee.duke.edu/courses/ece590_ecc/bounds.pdf). No novelty claim.

**Qualification.** `n` is the number of replacement steps (chain index), not the
number of stage types; the script's `max_chain_index_n = max_size - 1`. The audit
verifies the record-channel capacity, not a `2^r`-stage progressive poset chain.

### 2.2 T8 Prop. 3.3 printed witness correction

Wave-2 T8 §3.3 printed `{00,11}` (or `{01,10}`) as a two-state erasure under first-bit
deletion. Actual behavior `[C]`: `{00,11}` leaves records `0` and `1` (injective) and
`{01,10}` leaves `1` and `0` (injective); neither is an erasure. Corrected witnesses:
`{00,10}` both leave record `0`; `{01,11}` both leave record `1`; exact restoration is
impossible and the canonical functional closure collapses to `{00}` (resp. `{01}`).
The formal proposition (damage-record injectivity) stands; only the printed witness
was wrong (as also recorded in Wave-3 R4).

### 2.3 Strict-interior boundary correction

On the 3-leaf fork `s < p,q,r` with distinct labels and schema
`chain2_rooted_source` (boundary `s`), `s` is a common lower bound. `[C]`:
3 realizations; **literal T8 D4 gives 6 directed edges and a 2-step progressive chain**
among the three distinct types, because `↑A.support` contains `s` and hence all
leaves; **strict_interior gives 0 edges and 0 chain steps**, since the leaves are
pairwise incomparable. Repair: exact `False`, functional `True`, one ambiguous record
(`{s}` shared by all three types). This is the exact finite witness of the Wave-3 R4
boundary finding.

### 2.4 Exhaustive `≤4`-event labellings and quadrants

Unlabelled posets `n=1..4`: `1,2,5,16` (24). Isomorphism classes: uniform `24`,
binary `233`, distinct `242` (per `n`: `1,2,5,16`; `2,7,32,192`; `1,3,19,219`).
Under `chain2_rooted_source`, one-event interior damage, strict repair:

| regime | fabrics | exact=T,gen=F | exact=F,gen=T | exact=T,gen=T | functional=T,gen=T | strict gen | literal gen | CG2 | record-det exact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| uniform | 24 | 5 | 0 | **0** | 0 | 0 | 0 | 0 | 5 |
| binary | 233 | 26 | 62 | **0** | 8 | 62 | 87 | 0 | 26 |
| distinct | 242 | 0 | 138 | **0** | 12 | 138 | 187 | 24 | 0 |

**[C]/[D]:** on this schema and `≤4` events, no fabric has exact repair closure +
generativity, and none has record-deterministic exact closure + generativity. Uniform
labels collapse all types (no generativity); distinct labels make exact restoration
impossible (a fresh event cannot carry an erased unique label); binary labels produce
all three nonempty exact quadrants and 8 functional-both fabrics. Literal replacement
is weaker than strict (`87 vs 62` binary, `187 vs 138` distinct); distinct labels give
the only `CG2` fabrics (`24`).

### 2.5 Schema/interface dependence on `layered_copies` (7 events)

`layered_copies`: `s < X×2 < Y×2 < Z×2`, labels `S/X/Y/Z`:

| schema | real | strict edges | literal edges | max strict | max literal | gen strict | CG2 strict | exact | functional | record-det | cases | amb |
|---|---:|---:|---:|---:|---:|---|---|---|---|---|---:|---:|
| `point_free` | 7 | 18 | 18 | 3 | 3 | yes | yes | no | no | no | 7 | 1 |
| `chain2_free` | 18 | 64 | 64 | 2 | 2 | yes | yes | no | no | no | 36 | 4 |
| `chain2_rooted_source` | 18 | 20 | 58 | 2 | 2 | yes | yes | **yes** | **yes** | no | 18 | 2 |
| `chain2_rooted_target` | 18 | 20 | 20 | 2 | 2 | yes | yes | no | no | no | 18 | 2 |
| `chain2_rooted_typed_SX` | 2 | 0 | 2 | 0 | 0 | no | no | yes | yes | **yes** | 2 | 0 |
| `chain3_rooted_source` | 20 | 16 | 68 | 1 | 2 | yes | **no** | no | no | no | 40 | 3 |

All of realization count, edge count, chain depth, `CG2`, repair closure and record
determinism depend on the supplied schema/boundary/typing. Root source vs target
changes literal edges (`58 vs 20`) and functional closure (`True vs False`); typing
`S,X` collapses to 2 realizations, 0 strict edges and kills generativity while making
repair record-deterministic; the 3-chain schema separates literal vs strict `CG2`
(`2` vs `1`). A concrete strict progressive chain: `(s,x1) ⇒ (s,y1) ⇒ (s,z1)`
(indices `0→2→4`, types `(S,X),(S,Y),(S,Z)`).

### 2.6 Named controls (four quadrants + vacuity)

| control | real | cases | exact | functional | record-det | gen strict | max strict |
|---|---:|---:|---|---|---|---|---:|
| `V_uniform` (static redundant design) | 2 | 2 | yes | yes | yes | no | 0 |
| `single_pair` (unique pair) | 1 | 1 | no | no | no | no | 0 |
| `chain3_distinct` (fragile chain) | 3 | 3 | no | no | no | yes | 1 |
| `layered_copies` (copy layers) | 18 | 18 | yes | yes | no | yes | 2 |
| `fork3_distinct` (common lower bound) | 3 | 3 | no | yes | no | no | 0 |
| `antichain3` (vacuity) | 0 | 0 | no | no | no | no | 0 |

All four quadrants are witnessed: `(T,F)` `V_uniform`, `(F,T)` `chain3_distinct`,
`(T,T)` `layered_copies`, `(F,F)` `single_pair`. `antichain3` has zero realizations
and zero cases; closed predicates are `False` because they require a nonempty damage
class. `layered_copies` has existential exact repair + `CG2` but 2 ambiguous records,
so not record-deterministic. `V_uniform` and typed `S,X` are the only
record-deterministic exact controls and both are non-generative.

## 3. Repair/generativity separation — audit verdict

- **Both implications fail (separation confirmed)** `[C]/[D]`: `V_uniform` is
  exact- and record-deterministically repair-closed with no generative step;
  `chain3_distinct` is generative (`max chain 1`) with neither exact nor functional
  repair closure; `single_pair` is neither; `layered_copies` is both existentially.
- **Exact restoration vs functional repair** separate: `fork3_distinct` is
  functionally but not exactly repairable, with an ambiguous boundary-only record.
- **Missing witness:** no tested fabric has record-deterministic exact repair closure
  together with generativity. The T7 record bound does not forbid it at larger size
  (a 2-step chain needs `r≥2`), so this is an honest gap, not a no-go.
- **Small-fabric boundary:** exact repair + generativity is absent for all `≤4`-event
  fabrics in all three label regimes under `chain2_rooted_source`; the 7-event
  `layered_copies` is the minimal witness in this suite for the existential version.

## 4. Misses, qualifications and residual risks

1. **Record includes damaged ancestors.** `record_set = past(S) ∪ S` uses the
   original fabric. In `chain3_rooted_source` on `layered_copies`, **20/40** damage
   cases have the deleted interior event in `past(S)` (e.g. support `{s,x1,y1}`,
   damage `x1`, surviving `{s,y1}`, record includes `x1`). The record is therefore
   not carried only by the surviving support; it relies on the complete-fabric
   retention of events. This must be declared whenever comparing to the T8 D5
   "observer record on the damaged/surviving support" wording.
2. **Boundary damage untested.** `D ⊆ interior` by construction, so
   `boundary_lost_cases = 0` in every fabric and the boundary-lost branch in
   `analyze_repair` is dead code. Catastrophic boundary erasure (Wave-3 R4) is not
   in R6's class.
3. **Unmarked record key.** `record_key` canonicalizes the record without marking
   which event is the handed-over boundary; this can only coarsen the record and may
   over-report ambiguity in general. No false ambiguity was found on the controls
   (the ambiguous records are genuinely different types sharing a boundary-only or
   one-copy record), but a boundary-anchored decoder would be a stronger test.
4. **Bit-channel audit, not causal chain.** The exhaustive/fixed-channel audit
   establishes record capacity and the pigeonhole bound; no `2^r`-stage poset chain
   is constructed. The failing `2^r+1` check is only `r=1` (3 stages, 2 records,
   8 maps, 0 injective).
5. **Scope of exhaustive counts.** Only `chain2_rooted_source`, one-event interior
   damage, `≤4` events. `all_nonempty` is identical to `one_event` because every
   interior in that schema has size 1.
6. **Finite only.** No infinite fabrics, asymptotic families, CA dynamics, or
   intrinsic schema selection; labels, schemas, boundaries and damage modes are
   supplied. No conflict-fabric theorem (T7 Thm 3–5) is tested here.
7. **External/prior art.** Only the elementary Singleton bound was externally
   anchored (`[A]`, URL above, lecture notes; no novelty claim). Web search for
   causal-poset repair/generativity returned low-quality Zenodo preprints not used.
   Wave-2 T8 §3.3, Wave-3 R4, and Wave-4 T7/R7 are inherited internal sources; no
   new priority claim.

**Bottom line.** The Wave-4 R6 claims are now executed and audited `[C]`: the
`n ≤ 2^r - 1` record bound is tight for `r=1,2,3`; the T8 printed erasure witness is
corrected; literal T8 D4 collapses on a common-lower-bound boundary and
`strict_interior` removes the spurious chain; repair closure and generativity
separate in both directions; and repair/generativity/edge counts depend on schema,
boundary and typing. The three script bugs and the distinct-label under-enumeration
are fixed; the remaining limitations (record ancestors, boundary damage, unanchored
record key, no record-deterministic + generative witness) are explicit open items.
