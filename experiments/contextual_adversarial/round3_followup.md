# Round-3 adversarial follow-up — contextual witnesses on main (lane 7)

Status labels follow the repository protocol: **proved** (finite exact
certificate over the stated domain), **independently reproduced**,
**numerically supported**, **conjectural**, **refuted**.  All ranks are exact
rational/Fraction arithmetic; entropy equality is certified by exact integer
histograms (decimal entropy is descriptive only).  This follow-up reads main
lane-2/lane-4 data for collision-group lists, but its checkers are
self-contained in `round3_followup.py` (aside from this lane's exact rank and
charpoly helpers) and do not import any Round-3 lane implementation.

## Reproduction

```bash
python3 -m experiments.contextual_adversarial.round3_followup
python3 -m pytest -q tests/test_contextual_adversarial_round3_followup.py
```

Results file: `experiments/contextual_adversarial/round3_followup_results.json`.
Main data files used for collision-group membership and comparison:
`cut_spectra_w2h1.json` SHA-256
`6f6ca3f30315fadaae18d54fc9f4becf05bfdbe2fa519e26bf5db2fee89c0909`;
`ring_n3_graph_spectra.json` SHA-256
`a134a4c843a973e5c90b876ea24fe380a7933d9e7866be41f61da5dd3aaec837`.

## 0. Independent reproduction of the lane-2 cost tables

The checker re-implements from definitions the lane-2 `w=2,h=1` convention
(trace pair at `t=0` before update, final state after update) for all 51
contexts: 15 boundary alphabets × default trace+final, 27 observation
restrictions on `zero`/`free_all`/`alpha_0_3`, 5 feedback environments, 3
homogeneous rings `N=3,4,5`, and the block-zero/exterior-all ring case.  It
also re-implements the 8 closed-ring `N=3,h=1` observation modes.

Comparison against the main lane-2 JSON artifacts:
**15,104 rule-context entries (51×256 + 8×256), 0 mismatches.**
This is an independent exact reproduction, not a readback.

## 1. Rules 90 vs 150 at `w=2,h=1`

### Verified cut/static claims

Exact rational 7-cut spectra are identical for Rules 90 and 150:

- every single-party cut (`left_wall`, `right_wall`, `bottom`, `top`) has
  rank **4**, Gram charpoly `[1,-16,96,-256,256]`;
- `left_wall+bottom` and `left_wall+top` have rank **8**, Gram charpoly
  `[1,-16,112,-448,1120,-1792,1792,-1024,256,0,...]`;
- `left_wall+right_wall` has rank **16**, identical degree-16 charpoly.

Both rules are affine: Rule 90 `(a,b,d,e)=(1,0,1,0)`, Rule 150
`(1,1,1,0)`.  Independent BFM tripartite `g` of their `N=3` ring graph
tensors is **2** for both (`dim L=6`, local-trivial sum dim 4,
`s_bits=[2,2,2]`).  The free `w=2,h=1` MPO prefix-rank profile is identical
`[2,4,8,16,8,4,2]` (max bond 16); free time-cut ranks are `[4,4]`.

The lane-2 contextual cost values are also reproduced exactly: under zero
boundary + `final_only` (`trace=none, final=full`),
Rule 90 `(pb,mcc,classes)=(2,4,(4,4))` vs Rule 150 `(1,2,(2,2))`;
under zero trace+final, `(2,4,(4,4))` vs `(2,4,(4,2))`.

### Conventional output baselines already explain the separation

Zero-boundary output map `F_0` on `{0,1}^2`:

| baseline | Rule 90 | Rule 150 |
|---|---:|---:|
| labeled map `x -> F_0(x)` | `[0,2,1,3]` (bit swap) | `[0,3,3,0]` |
| image size | **4** | **2** |
| GF(2) affine-part rank | **2** | **1** |
| output entropy under uniform `x` | **2 bits** | **1 bit** |
| histogram over outputs `0..3` | `[1,1,1,1]` | `[2,0,0,2]` |
| preimage multiset | `[1,1,1,1]` | `[2,2]` |
| bijective | **true** | **false** |
| functional graph | cycles `(1,1,2)`, max depth 0 | cycle `(1)`, max depth 2 |

In this `h=1` context the quotient has class counts
`[|image F_0|, |image F_0|]`, so image size alone gives `ceil(log2 4)=2`
vs `ceil(log2 2)=1` bits.  **Verdict: collapse.**  The 90/150 witness is
already separated by conventional output image size, affine rank, entropy,
bijectivity, and transition structure; it does not show context dependence
beyond the zero-boundary output map.  (Under free boundary both have uniform
output histogram `[4,4,4,4]`/entropy 2, so the separation is specifically the
declared zero-boundary fixed-output task.)

## 2. Closed-ring `N=3`: Rules 102 vs 170

Independent exact checks reproduce:

- both rules are affine and have identical three-party graph cut signatures:
  rank **4**, Gram charpoly `[1,-8,24,-32,16]` on each party;
- independent BFM tripartite `g=0` for both;
- closed-ring `N=3,h=1` `final_full`: Rule 102 `(2,4,(4,4))`, Rule 170
  `(3,8,(8,8))`;
- parity observation: `(1,2,(2,1))` vs `(1,2,(2,2))`.

Ring one-step output map baselines:

| baseline | Rule 102 | Rule 170 |
|---|---:|---:|
| map | `y_i=x_i xor x_{i+1}` | `y_i=x_{i+1}` (cyclic shift) |
| image size | **4** (even-parity subspace) | **8** |
| GF(2) affine rank | **2** | **3** |
| output entropy (uniform `x`) | **2 bits** | **3 bits** |
| histogram | `[2,0,0,2,0,2,2,0]` | `[1,1,1,1,1,1,1,1]` |
| preimage multiset | `[2,2,2,2]` | eight 1s |
| bijective | **false** | **true** |
| functional graph | cycles `(1,3)`, max depth 1 | cycles `(1,1,3,3)`, depth 0 |

For `final_full`, quotient class counts are `[|image F|, |image F|]`, so the
image sizes 4 vs 8 exactly give 2 vs 3 bits.  **Verdict: collapse.**  Output
image size / entropy / rank / bijectivity / transition structure already
explain the 102/170 separation; no static-cut-specific contextual effect
remains.

## 3. Collision-group scan (open `w=2,h=1` and ring `N=3`)

### Exact scan definition and counts

- Open `w=2,h=1` full 7-cut collision groups: **53 groups, 596 pairs**.
- Closed-ring `N=3` graph collision groups: **15 groups, 3,328 pairs**.
- All 51 open contexts and 8 ring contexts were recomputed independently and
  matched lane-2 JSON with **0 mismatches / 15,104 entries**.

Open pair differences over the lane-2 50-context set (excluding the separate
`ringzero` extension) match lane 2 exactly: **468 pairs with any cost
difference, 240 pairs with a persistent-bit difference**.  Adding the
`ringzero[N3_all]` block-zero/exterior-all context raises the persistent-bit
difference count to **312** (the extra differences are explained below by a
trivial zero-initial output image, e.g. Rules 18/132).

### Strong collapse result for `h=1`

For every `h=1` total-input context, the layer-0 quotient signature of an
initial state `x` is exactly
`(trace_label(x), (final_label(F_b(x)))_{b in A})`; layer-1 classes are the
distinct final labels.  Therefore the **initial-state-indexed response
distribution** (the counts of each response tuple over `x`) determines the
contextual quotient class counts.  Scanning every pair against this baseline
gives:

- **0 pairs** among 596 open collision pairs with equal full response
  distribution in any differing context yet different `C(R|E)`;
- **0 pairs** with equal labeled zero-boundary output map yet different `C`
  (there are 0 such survivors even under the weaker zero-summary check);
- **0 pairs** among 3,328 ring collision pairs with equal full response
  distribution in any differing context yet different `C`.

Thus within the scanned lane-2 `h=1` collision groups, no separation survives
a full task-output response baseline; every difference is a conventional
output-map/response difference.  The weaker marginal baselines below leave
only small, explainable survivors.

### Marginal-baseline survivors (exact list)

Let `zero_summary` require equality of the zero-boundary full-state map's
image size, GF(2) affine-part rank, entropy/histogram, preimage multiset and
bijectivity.  Let `free_summary` additionally require equality of the
free-boundary output histogram, image, multiset, entropy, and per-boundary
image-size profile.

| scan filter | count | smallest pair / note |
|---|---:|---|
| same `zero_summary`, any cost diff (incl. ringzero extension) | 30 | 18/132 (ringzero only: image of `F_r(0,{0,3})` 2 vs 1, pb 1 vs 0) |
| same `zero_summary`, symmetric observation differs | 12 | 30/135 (class count only; see below) |
| same `zero_summary`, symmetric observation + pb differs | 8 | 57/108 (see below) |
| same `zero_summary` + `free_summary`, any cost diff | 10 | 18/132, 24/66, 30/135, ... |
| same `zero_summary` + `free_summary`, symmetric observation differs | **4** | 30/135, 86/149, 106/169, 120/225 |
| same `zero_summary` + `free_summary`, symmetric observation + pb differs | **0** | none |
| same labeled zero-boundary map, cost differs | **0** | none |
| equal full response distribution in differing context, cost differs | **0** | none (open and ring) |

**Smallest symmetric-observer survivor, class-count only: Rules 30 vs 135.**
Both have identical:

- zero-boundary summary: image 3, GF(2) affine rank 1, entropy 1.5 bits,
  non-bijective, histogram `[1,1,0,2]`, multiset `[2,1,1]` (labeled maps
  differ: `[0,3,3,1]` vs `[3,1,3,0]`);
- free-boundary output histogram `[4,4,4,4]` and per-boundary image sizes
  `[3,3,3,3]`;
- **all four fixed-boundary marginal histograms**: b0 `[1,1,0,2]`,
  b1 `[0,2,1,1]`, b2 `[1,1,2,0]`, b3 `[2,0,1,1]`, all images 3;
- identical 7-cut spectra (independently verified).

They differ under zero-boundary `parity_trace+final`: Rule 30
`(pb,mcc,cc)=(2,3,(3,3))` vs Rule 135 `(2,4,(4,3))`; persistent bits are
**the same (2)** and only layer-0 class count differs.  The full response
supports are 3 vs 4, so the difference is exactly the joint
trace-output response table, not a hidden state effect.  Note also
`D(30)=135` under bit-complement duality (dual boundary is complemented);
this pair is the smallest of four symmetric-context marginal survivors
`{30,135},{86,149},{106,169},{120,225}`.

**Smallest zero-summary persistent-bit survivor: Rules 57 vs 108.**

- Zero-boundary summaries are identical and strong: both maps are **bijective**
  (permutations of 4 states), image 4, affine rank 2 (both affine? no:
  `affine_form` is None for both; GF(2) affine-part rank proxy 2), entropy
  2 bits, uniform histogram `[1,1,1,1]`, labeled maps `[3,2,0,1]` vs
  `[0,1,2,3]`.
- Under zero (and `alpha_0_3`) `parity_trace+parity_final`, Rule 57 has
  `(2,4,(4,2))` vs Rule 108 `(1,2,(2,2))`: persistent bits 2 vs 1 under a
  reflection-symmetric observation/boundary.
- However `free_summary` fails: free output histograms are `[3,5,5,3]` vs
  `[5,3,3,5]`; fixed-boundary profiles differ (b1 image sizes 2 vs 4 etc.);
  full response support under the differing context is 4 vs 2 (Rule 57's
  parity-pair response uses all four `(trace parity, final parity)` pairs;
  Rule 108 uses only the diagonal).  The labeled zero-boundary maps also
  differ.  Hence the zero/free marginal filter eliminates this witness; only
  the zero-boundary marginal baseline leaves it as a persistent-bit survivor.
- The eight zero-summary symmetric persistent-bit pairs are
  `{57,108},{57,147},{99,108},{99,147},{108,156},{108,198},{147,156},{147,198}`,
  all failing `free_summary`.

**Smallest zero+free marginal persistent-bit survivor: Rules 24 vs 66.**
They are exact left-right reflections (`reflection(24)=66`); their only cost
differences are under left/right-oriented trace observations
(`zero:left_trace+final`, `zero:right_trace+final`, `zero:left_trace+parity_final`,
`alpha_0_3:left_trace+parity_final`).  Under all reflection-symmetric
observations/boundaries they have no difference.  This is a labeled
orientation artifact, not a new contextual invariant.

### Ring `N=3` scan

No ring collision pair with identical output baseline (image, affine rank,
entropy, bijectivity, labeled output histogram, preimage multiset) has a
persistent-bit difference: `same_ring_summary_pb_survivors = []`.  There are
**8 pairs** with identical ring summary that differ only in class count
(`mcc`/layer-0 count 7 vs 8, `pb=3` both) under `ends+final_full`; smallest
**13 vs 37**:

- Rule 13 `(3,7,(7,5))` vs Rule 37 `(3,8,(8,5))`.

The differing context's full response support differs (7 vs 8), so these are
also visible in the conventional task-output response table; no persistent-bit
separation survives.

## 4. Ordering-reversal witnesses

### 4.1 Rules 80 vs 95 (`w=3,h=1`, default trace+final, `alpha_0` vs `alpha_1`)

Exact reproduced values:

| context | Rule 80 `(pb,mcc,cc)` | Rule 95 `(pb,mcc,cc)` |
|---|---|---|
| `alpha_0` (L=R=0) | `(3,8,(8,4))` | `(2,4,(4,2))` |
| `alpha_1` (L=0,R=1) | `(2,4,(4,2))` | `(3,8,(8,4))` |

Both rules are nonlinear.  Conventional fixed-boundary full-output baselines
reverse exactly:

| baseline | Rule 80 b0 | Rule 95 b0 | Rule 80 b1 | Rule 95 b1 |
|---|---:|---:|---:|---:|
| image size | **4** | **2** | **2** | **4** |
| entropy (bits, hist) | 1.811 (`[3,0,1,0,3,0,1,0]`) | 0.811 (`[0,0,0,0,0,2,0,6]`) | 0.811 (`[6,0,2,0,0,0,0,0]`) | 1.811 (`[0,1,0,3,0,1,0,3]`) |
| GF(2) affine-part rank | 2 | 0 | 1 | 1 |
| bijective | false | false | false | false |

The layer-1 final-full class counts (`4` vs `2`, then `2` vs `4`) equal
exactly the fixed-boundary output image sizes.  **Verdict: collapse to
conventional output image/entropy reversal** under swapping the fixed
boundary; no extra contextual memory effect.

### 4.2 Rules 90 vs 170 (`w=2,h=1`, zero boundary, observation-swap reversal)

Exact reproduced values:

| observation (zero boundary) | Rule 90 | Rule 170 |
|---|---|---|
| `final_only` | `(2,4,(4,4))` | `(1,2,(2,2))` |
| `parity_trace+parity_final` | `(1,2,(2,2))` | `(2,4,(4,2))` |

Both are affine.  Conventional baselines:

- zero-boundary full map: Rule 90 `[0,2,1,3]` (swap) image **4**, affine rank
  **2**, entropy **2**, bijective **true**, cycles `(1,1,2)`; Rule 170
  `[0,0,1,1]` image **2**, rank **1**, entropy **1**, bijective **false**,
  cycle `(1)`, max depth 2.
- Under `parity_trace+parity_final`, the observed response support (and
  marginal uniform support) is **2** for Rule 90 (`(0,0)` and `(1,1)`, entropy
  1 bit) vs **4** for Rule 170 (all four parity pairs, entropy 2 bits).

Thus `final_only` ordering is output image `4>2`, while
`parity_trace+parity_final` ordering is observed support `2<4`.  **Verdict:
collapse to a trivial observation-mode change** on the same zero-boundary map,
fully tracked by the task-relevant output distribution.

### 4.3 Lane-4 Rules 1 vs 127 reversal (`w=3,T=2`, endpoint outputs)

Exact reproduced endpoint quotient values (all 8 initial states, endpoint
outputs after each update, no final observation):

| environment | Rule 1 `(pb,mcc,cc)` | Rule 127 `(pb,mcc,cc)` |
|---|---|---|
| fixed0 | `(2,4,(4,4,1))` | `(0,1,(1,1,1))` |
| fixed3 | `(0,1,(1,1,1))` | `(2,4,(4,4,1))` |
| free | `(2,4,(4,4,1))` | `(2,4,(4,4,1))` |

Independent static/ordinary baselines confirm:

- both nonlinear (`affine_form=None`), non-bijective, closed-ring one-step
  image size **2**;
- identical one-step ring graph party cuts: rank **3** on every party, Gram
  charpoly `[1,-8,10,-3,0]`;
- open fixed-boundary endpoint output baselines:
  - fixed0: Rule 1 image **4**, hist `[5,1,1,1]`, entropy 1.549; Rule 127
    image **1**, hist `[0,0,0,8]`, entropy 0;
  - fixed3: Rule 1 image **1**, hist `[8,0,0,0]`, entropy 0; Rule 127 image
    **4**, hist `[1,1,1,5]`, entropy 1.549;
  - `GF(2)` affine-part rank is 2 vs 0 under fixed0 and 0 vs 0 under fixed3.

Layer-1 class counts equal exactly the endpoint image sizes (4 vs 1 and 1 vs
4).  **Additional trivial-symmetry attack:** Rule 127 is the bit-complement
dual `D(1)=127`, and boundary 3 is the bitwise complement of boundary 0:
\[
F_{D(r)}(\neg x,\neg b)=\neg F_r(x,b)
\]
verified for all 8 states × 4 boundaries.  Consequently Rule 127 under fixed0
is literally Rule 1 under fixed3 (both `[1,1,1]`/0 bits), and Rule 127 under
fixed3 is Rule 1 under fixed0 (both `[4,4,1]`/2 bits).  The two-rule
"ordering reversal" is therefore the same single rule under a bijective
complement relabeling of initial states, boundary, and outputs, plus the
trivial endpoint image-size swap.  **Verdict: collapse on both counts.**

## 5. Strongest negative result

For every audited merged contextual witness in this follow-up:

1. Rules 90 vs 150 and 102 vs 170 are separated by conventional output image
   size / affine rank / entropy / bijectivity / transition structure, and
   under `h=1` the quotient cost is `ceil(log2 |image F_0|)` (or exactly the
   observed response support), so cut-spectrum identity does no work.
2. Across all 596 open `w=2,h=1` and 3,328 ring `N=3` lane-2 collision pairs,
   **no pair** has identical individual cut spectra and identical full
   initial-state-indexed output response distribution (nor identical labeled
   zero-boundary map) yet different `C(R|E)`.  All marginal-baseline
   survivors either
   - have same persistent bits and differ only in a layer class count
     (30/135 etc., directly visible in the joint response table), or
   - differ in free/fixed output distributions or labeled fixed-boundary maps
     (e.g. 57/108), or are left-right orientation artifacts (e.g. 24/66).
3. The 80/95, 90/170, and lane-4 1/127 reversals are all reproduced exactly,
   but each is a conventional output image/support reversal under the
   environment change; 1/127 is additionally exact bit-complement rule/boundary
   duality.
4. No claim here says cut spectra are useless as static baselines in other
   tasks; the result is that these merged `h=1` contextual witnesses are
   explained by task-output distributions and do not survive strong
   conventional baselines.

## 6. Open risks and scope

- All collapse statements are finite exact checks over the declared `h=1`
  `w=2`/ring `N=3` domains and the 51 open/8 ring contexts; longer horizons
  (`h>=2`) are not covered by the response-distribution structural argument
  and may retain hidden response differences not visible in one-step output
  summaries.
- Open collision-group membership was read from the lane-2 data artifacts
  (SHA-256 recorded); exact rational 7-cut spectra were independently verified
  for all published witnesses/survivors (90/150, 102/170, 30/135, 57/108,
  24/66, 1/127 ring cuts), but not recomputed for all 256 rules from scratch.
- The output baseline includes exact marginal histograms and full labeled
  response functions; different definitions of "entropy" or "rank" for
  nonlinear maps (e.g., affine-part GF(2) rank vs support rank) must be
  stated; our equalities use exact histograms and exact labeled maps, not
  decimal entropy.
- The `ringzero[N3_all]` context is one extra context beyond lane-2's 50-context
  collision scan; it is included separately and changes only counts
  (persistent-bit diff pairs 240→312), not the collapse conclusion.
