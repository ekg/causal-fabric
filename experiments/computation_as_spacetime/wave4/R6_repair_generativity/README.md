# R6 — Repair closure, generativity, record bound and schema dependence (Wave 4; executed Wave 5)

Exact finite experiment for Wave-2 T8 (replacement/repair), Wave-3 R4 (strict-interior
correction and T8 witness erratum), and Wave-4 T7 §5 (exact-restoration record bound).
This directory was left unexecuted in Wave 4; Wave 5 ran it, audited the finite claims,
and fixed three execution/enumeration bugs (below).

**Evidence labels.** `[C]` exact finite computation committed here (`results.json`,
tests); `[D]` definition/derivation in this audit; `[W2]/[W3]/[W4]` inherited definition
or result from a Wave-2/3/4 note; `[A]` external anchor read only as background; `[OPEN]`.

## Files

- `r6_repair_generativity.py` — stdlib-only experiment; regenerates `results.json`
  next to itself.
- `results.json` — exact computed output (deterministic, ~644 KB).
- `tests/test_r6_repair_generativity.py` — 13 unittest checks, including an
  independent route for the record bound, fork conditions and T8 erasure, plus a
  live-run/committed-JSON equality check.
- `README.md` — this file.
- `../../../../notes/computation_as_spacetime/wave5/R6_repair_generativity.md` —
  Wave-5 audit note (exact outputs, misses, residual risks).

Run from this directory:

```bash
python3 r6_repair_generativity.py
python3 -m unittest -v tests/test_r6_repair_generativity.py
```

## Carrier and definitions

Finite complete labelled causal fabrics (finite labelled posets; no slices, clocks,
coordinates, metric, schedule or automaton update). A schema `Schema(events, covers,
boundary, typed_labels, label_groups)` is realized by an induced labelled order
embedding of its events into the fabric; support is the image, interior is
`support - boundary_image`. Realizations are deduplicated by `(support, boundary_image)`
and typed by the canonical labelled induced subposet with boundary events marked.

Replacement `A ⇒ B` requires: same boundary image; disjoint interiors; and the literal
T8 D4 condition `B.support ⊆ ↑A.support`. The **strict_interior** variant additionally
requires `B.interior ⊆ ↑A.interior` whenever `A.interior` is nonempty (Wave-3 R4
correction for common-lower-bound boundaries). A **progressive chain** is a
replacement path with pairwise distinct realization types; `generative_step` is a path
of ≥1 step, `CG2` of ≥2 steps.

Damage `D` is a nonempty subset of `A.interior`. A **repair candidate** `B` keeps the
boundary image, has `B.interior` disjoint from both surviving support `S = A.support - D`
and `D`, and satisfies `B.interior ⊆ ↑S_int` (strict variant; fallback
`B.support ⊆ ↑S` when `S_int = ∅`). **Exact** repair exists iff some candidate has
`type_key(B) = type_key(A)`; **functional** repair iff some candidate exists.
The surviving record is the labelled causal past of `S`, `past(S) ∪ S`; it is
**record-deterministic** when, in addition to existential exact closure, no record key
is shared by two distinct realization types.

## Exact results `[C]`

### 1. Exact-restoration record bound (`n ≤ 2^r - 1`)

Adversarial audit: every subset `S ⊆ {0,1}^N` for `N = 2,3,4`, required to be
injective under deletion of *any* single coordinate (so every surviving record is
`r = N-1` bits). Exhaustive counts: `16`, `256`, `65536` subsets.

| code bits `N` | surviving `r` | max design size | max stages | chain index `n` | bound `2^r-1` | tight | witness |
|---:|---:|---:|---:|---:|---:|---|---|
| 2 | 1 | 2 | 2 | 1 | 1 | yes | `{01,10}` (odd parity) |
| 3 | 2 | 4 | 4 | 3 | 3 | yes | even parity `{000,011,101,110}` |
| 4 | 3 | 8 | 8 | 7 | 7 | yes | odd parity coset (`0001,0010,0100,0111,1000,1011,1101,1110`) |

Fixed-damage channel (`r` record bits + one sacrificial bit): exhaustive max design
size `2^r` and max chain index `2^r - 1` for `r = 1,2,3` (`2,4,8` stages); tight; the
decoder deletes the sacrificial bit. Failure at `2^r + 1` stages: for `r = 1`, all
`8` maps from 3 stages to 2 records enumerated, `0` injective.

Interpretation of `n`: the bound is on the chain *index* `n` (replacement steps), i.e.
a progressive chain has at most `2^r` distinct stage types; T7 §5 writes `n+1 ≤ 2^r`.
The exhaustive code check confirms the bound is tight for `r = 1,2,3`; the pairing
`x ↔ x ⊕ e_i` proves `|S| ≤ 2^{N-1}` for all `N` and parity attains it (the elementary
binary Singleton bound with `d = 2`; see external note below).

### 2. T8 Prop. 3.3 printed-witness correction

The printed Wave-2 T8 witness `{00,11}` (or `{01,10}`) under first-bit deletion is
**injective** (`{0,1}`), so it was not an erasure witness. Corrected witnesses:
`{00,10}` collapses both states to record `0`; `{01,11}` collapses to record `1`.
In both corrected cases exact restoration is impossible and the canonical functional
closure is `{00}` (resp. `{01}`).

### 3. Common-lower-bound correction (3-leaf fork)

`fork3_distinct` (`s < p,q,r`, distinct labels) under `chain2_rooted_source` (boundary
`s`): 3 realizations; `s` is a common lower bound. Literal T8 D4 gives all **6**
directed replacement edges and a spurious 2-step progressive chain among the three
distinct types. Strict-interior requires `B.interior ⊆ ↑A.interior`; leaves are
pairwise incomparable, so **0** edges and **0** chain steps remain. Repair: existential
exact `False`, functional `True`, one ambiguous record (`{s}` shared by all three
types).

### 4. Exhaustive labelled posets on ≤ 4 events

Unlabelled poset counts: `1,2,5,16` for `n = 1..4` (total 24).
Isomorphism classes by label regime: **uniform 24**, **binary 233**, **distinct 242**
(per `n`: uniform `1,2,5,16`; binary `2,7,32,192`; distinct `1,3,19,219`; the last
equals the labelled-poset counts and is the fixed enumeration; the original script
under-counted distinct labels as 24 because it used one fixed labeling per unlabelled
class). Schema `chain2_rooted_source`, single-event deletion, strict repair.

| regime | fabrics | exact=T,gen=F | exact=F,gen=T | exact=T,gen=T | functional=T,gen=T | strict gen | literal gen | CG2 | record-det exact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| uniform | 24 | 5 | 0 | **0** | 0 | 0 | 0 | 0 | 5 |
| binary | 233 | 26 | 62 | **0** | 8 | 62 | 87 | 0 | 26 |
| distinct | 242 | 0 | 138 | **0** | 12 | 138 | 187 | 24 | 0 |

Findings: on this schema and `≤4` events, no fabric has exact repair closure together
with generativity, and none has record-deterministic exact closure together with
generativity. Uniform labels kill generativity (one type); distinct labels kill exact
restoration (a fresh event cannot carry an erased unique label); binary labels produce
all three nonempty exact quadrants and functional-both quadrant. Literal replacement
generates more fabrics than strict (`87 vs 62` binary, `187 vs 138` distinct), and
distinct labels are the only regime with `CG2` on `≤4` events (24 fabrics).

### 5. Schema/interface dependence (`layered_copies`, 7 events)

Same fabric `s < X×2 < Y×2 < Z×2` under six schemas:

| schema | real | strict edges | literal edges | max strict | max literal | gen strict | CG2 strict | exact | functional | record-det | cases | amb |
|---|---:|---:|---:|---:|---:|---|---|---|---|---|---:|---:|
| `point_free` | 7 | 18 | 18 | 3 | 3 | yes | yes | no | no | no | 7 | 1 |
| `chain2_free` | 18 | 64 | 64 | 2 | 2 | yes | yes | no | no | no | 36 | 4 |
| `chain2_rooted_source` | 18 | 20 | 58 | 2 | 2 | yes | yes | **yes** | **yes** | no | 18 | 2 |
| `chain2_rooted_target` | 18 | 20 | 20 | 2 | 2 | yes | yes | no | no | no | 18 | 2 |
| `chain2_rooted_typed_SX` | 2 | 0 | 2 | 0 | 0 | no | no | yes | yes | **yes** | 2 | 0 |
| `chain3_rooted_source` | 20 | 16 | 68 | 1 | 2 | yes | **no** | no | no | no | 40 | 3 |

Thus all of realization count, edge count, chain depth, `CG2`, and repair determinism
change with schema/interface: root position changes ambiguity; typing collapses the
fabric to 2 realizations and kills generativity; the 3-chain schema shows literal vs
strict changing `CG2` (`2` vs `1`). A concrete strict chain is
`(s,x1) ⇒ (s,y1) ⇒ (s,z1)` (indices `0 → 2 → 4`), types `(S,X),(S,Y),(S,Z)`.

### 6. Named controls (four quadrants + vacuity)

| control | real | cases | exact | functional | record-det | gen strict | max strict |
|---|---:|---:|---|---|---|---|---:|
| `V_uniform` (static redundant design) | 2 | 2 | yes | yes | yes | no | 0 |
| `single_pair` (unique pair) | 1 | 1 | no | no | no | no | 0 |
| `chain3_distinct` (fragile chain) | 3 | 3 | no | no | no | yes | 1 |
| `layered_copies` (copy layers) | 18 | 18 | yes | yes | no | yes | 2 |
| `fork3_distinct` (common lower bound) | 3 | 3 | no | yes | no | no | 0 |
| `antichain3` (vacuity) | 0 | 0 | no | no | no | no | 0 |

All four `(exact, generative)` quadrants are witnessed: `(T,F)` `V_uniform`,
`(F,T)` `chain3_distinct`, `(T,T)` `layered_copies`, `(F,F)` `single_pair`.
`antichain3` has no realization and no damage case; closed predicates are `False`
because they require a nonempty damage class. `layered_copies` gives existential
exact repair + `CG2` but fails record-determinism (2 ambiguous records); no control
witnesses record-deterministic exact repair + generativity.

## Bug fixes found on execution (Wave 5 audit)

1. `design_exact_under_masks` crashed with `IndexError` on the empty design set
   (fixed-damage channel loop); fixed by vacuous `True`.
2. `code_repair` record-dict comprehension referenced an undefined loop variable `x`;
   fixed to key by the surviving record `rec`.
3. Distinct-label regime under-enumerated: it canonicalized one fixed labeling per
   unlabelled class (24 total) instead of all `n!` distinct-label assignments
   (`1,3,19,219`; 242 total). Fixed; binary and uniform counts unchanged (233, 24).
4. Added `witness_parities` (witness parity class) and `CG2_literal` in the schema
   table; no prior field removed.

## External anchor and prior-art hygiene `[A]`

The record bound is the elementary binary Singleton bound with distance `d = 2`
(`|C| ≤ 2^{N-d+1} = 2^{N-1}`), attained by single-parity-check codes. Anchor read
this pass: Hanwen Yao, *Bounds on Code Parameters*, Duke ECE 590 lecture notes,
16 Jan 2025, Theorem 1 and Example 1 (single parity-check achieves the bound),
https://pfister.ee.duke.edu/courses/ece590_ecc/bounds.pdf. No novelty is claimed for
the coding bound, replacement, repair-injectivity, or poset enumeration. Wave-2 T8
§3.3, Wave-3 R4, and Wave-4 T7 remain the source of the T8 erratum, boundary
correction and record-bound statement; no new external search was used for those
internal definitions. (A web search for causal-poset
repair/generativity returned only low-quality Zenodo preprints not used as evidence.)

## Misses and limitations

- **Record includes damaged ancestors (inherited definition).** `record_set =
  past(S) ∪ S` is computed in the original fabric; in `chain3_rooted_source` on
  `layered_copies`, `20/40` damage cases have the deleted interior event `D` still in
  `past(S)` (e.g. support `{s,x1,y1}`, damage `x1`, surviving `{s,y1}`, record
  includes `x1`). Thus the "surviving record" can include damaged causal ancestors.
  This is a modeling choice (the complete fabric retains events) but must not be read
  as a record carried only by the surviving support.
- **Boundary damage not tested.** Damage sets are subsets of the interior only, so
  `boundary_lost_cases = 0` for every fabric; the boundary-lost branch is dead code.
  Catastrophic boundary erasure (Wave-3 R4 `{s}` case) is outside R6's declared class.
- **Record key is unmarked.** `record_key = canonical_labelled(record_set)` forgets
  which record event is the handed-over boundary; an anchored decoder could be
  strictly finer. No false ambiguity was found on the named controls, but the
  record-determinism test is unanchored.
- **Record bound is audited on bit-record channels, not as a causal chain.** The
  exhaustive state-set audit and fixed channel quantify record capacity, but R6 does
  not construct a `2^r`-stage progressive poset chain or a failing `2^r+1` chain; the
  pigeonhole link is theorem-level (T7 §5) plus the explicit 3-stage/2-record check.
- **One schema for exhaustive fabrics.** All `≤4`-event quadrant counts use only
  `chain2_rooted_source` with one-event interior damage; they are not claims across
  schemas or damage modes. `all_nonempty` is identical to `one_event` here because
  every interior has size 1.
- **No record-deterministic exact repair + generativity witness** on `≤4` events or in
  the named controls; `layered_copies` is existential only. Whether the two can
  coexist in a finite complete fabric at larger size remains `[OPEN]`.
- **T7 conflict theorems not tested here.** The carrier is conflict-free posets;
  T7 Theorems 3–5 (branch repair, covering redundancy, conflict generativity) are
  R7's domain, not R6's.
- **Finite only.** `≤4`-event exhaustive enumeration, 7-event controls, code audit
  `N ≤ 4`, fixed channel `r ≤ 3`. No asymptotic, infinite-fabric, or CA claim.
