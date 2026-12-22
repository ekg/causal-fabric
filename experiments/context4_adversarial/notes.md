# Round 4 lane 8 — adversarial replication notes

Status labels follow the repository protocol: **proved**, **independently
reproduced**, **numerically supported**, **conjectural**, **refuted**.
All checks below use exact integer/rational or GF(2) arithmetic; no floating
point or SVD is used as a certificate.  This lane imports no Round-4 lane
module; the implementations in `experiments/context4_adversarial/` were
derived from the Round-3 definitions and the Round-4 claims being audited.
Other lane artifacts were read only from their committed git branches.

## Reproduction

```bash
python3 -m experiments.context4_adversarial.run_all
python3 -m pytest -q tests/test_context4_adversarial.py
```

* `run_all` writes `experiments/context4_adversarial/results.json` and fails
  with a non-zero exit code if any certificate assertion fails.
* Full runtime is about 90 s; most of it is exact Q Gram characteristic
  polynomials for all 256 rules at `(2,2)` and `(1,3)` plus graph-isomorphism
  certificates for all 2,184 exact-spectrum collision pairs.
* Tests take about 10 s and re-run the small solvers, fresh witnesses, and
  every lane-4 audited pair locally, then validate the stored JSON summary.

## 1. Response-equality collapse and its exact failure boundaries

### 1.1 Intrinsic collapse (independently reproduced)

`collapse_audit.exhaustive_small_scan` enumerates 48 two-state one-input
binary-output Mealy regions (16 transition/output tables x 3 initial sets),
4 singleton observation environments (4 maps `{0,1}->{0,1}`), and the three
signature horizons T1, T2, stationary.  Equal pointwise E-response profiles
gave **528 profile-equality cost checks with 0 violations**, and the sets of
feasible bounded replacement-table signatures were identical for every
stationary profile group (**0 mismatches**).  This is a direct finite check of
the definitional theorem: for a fixed intrinsic replacement class, the
feasible replacement set is a function of the declared E-response profile
alone.  Changing the declared interface, initial set, or horizon changes the
specification and is not a counterexample.

### 1.2 Quotient-of-R does not collapse under restricted behavior

The same scan produced **32 quotient-of-R cost violations**: full-output
congruences preserve raw interface outputs, while the environment may only
observe a coarse function of them.  Explicit witness:
`R_parity2` (2-cycle outputs 0,1) and `R_parity4` (4-cycle outputs 0,1,2,3)
under fixed input 0 and observation `b mod 2` have identical E-response
profiles at T1, T2, T3 and stationary (0 arbitrary bits both, stationary
arbitrary cost 2 states / 1 bit each), while ordinary full-output minimum
quotient states are **2 vs 4** (bits **1 vs 2**).  This independently
reproduces lane 1's L1R4-002 boundary: quotient collapse needs full interface
response equality, not merely E-restricted response equality.

### 1.3 Distributional/aggregate signatures are weaker than pointwise response

* `R_not_a` (1 state; deterministic output `not a`) and
  `R_parity_accumulate` (2-state cumulative parity, output = next state) have
  exactly equal uniform i.i.d. output-trace distributions for lengths 1–4
  under the fully distinguishing singleton environment (both are bijections
  from input words to output words, exact support 2^n each), yet their
  pointwise response profiles differ and their stationary arbitrary costs are
  **1 state / 0 bits vs 2 states / 1 bit**.
* At `w=2,h=2` over 100 open contexts, grouping rules by the joint histogram
  of `(stream,response)` (which forgets which initial state produced which
  response tree) yields **40 equal-group cost mismatches**, and grouping by
  the flat response histogram yields **157**.  Example (joint histogram):
  rules 66/68 under alphabet `{0,1,2,3}`, trace `none,none`, final `site0`,
  have persistent bits **2 vs 1** despite equal aggregate histogram.
  For contrast, full initial-state-indexed behavior and the multiset of
  per-initial-state response trees both give **0 mismatches** across all 100
  contexts.  Thus "response distribution" must be defined as pointwise
  initial-state-indexed response (or at least the tree multiset), not as an
  aggregate marginal.

### 1.4 Initial sets, hidden initial states, and horizon transfer

* Initial-set change: `R_const0` and `R_two_consts` are response equal with
  fixed `S0={0}` (0 bits both); allowing all states as initial makes the
  second expose two distinct response vectors, 1 bit (**0 vs 1**).
* Hidden environment initial state: under `E_multi_init`, comparing only
  `q0` makes `R_const0` and `R_delayed_switch` response equal, but the full
  declared `Q0={q0,q1}` responses differ; exhaustive one-state replacement
  search finds **1** valid table for `R_const0`, **0** for `R_delayed_switch`
  while identity 2-state replacement is valid and the final observations
  differ.
* Finite horizon vs stationary: `R_delay2` vs `R_const0` have equal full
  profiles at T1 and T2 (layered costs 0 bits both; at T2 each layer has one
  reachable state), differ at T3, and have stationary costs **3 states /
  2 bits vs 1 state / 0 bits**.  Conversely equal h=2 response trees may
  diverge at h=3: rules 7/11 under trace `none,none` and final `site0` have
  equal h=2 tree multisets and different h=3 tree multisets.  Likewise h=1
  full response matching does not fix h=2 cost (example rules 2/253: h=2
  persistent bits 2 vs 1).  All are horizon/context changes, not violations
  of same-context same-horizon collapse.

## 2. Partial observation / don't-care cover versus quotient

### 2.1 Lane-2 S3 witness and smallest enumeration (independently reproduced)

For the 3-state 1-input free-DC spec `S3` (transitions `0->0,1->2,2->1`,
outputs `DC,0,1` on the single input, initial `{0,1}`):
compatibility is `0~1`, `0~2`, `1!~2`; minimum closed cover is
`{{0,1},{0,2}}` with **2 states / 1 bit**, and the constructed 2-state
replacement validates by simulation; minimum partition quotient is **3
states / 2 bits**; exhaustive enumeration over concrete-output replacement
tables confirms no 1-state replacement and a valid 2-state replacement.
In the declared 3-state one-input total-transition DC/0/1 class there are
**6 strict-gap specs out of 729**, all state-relabeling isomorphic to S3;
the n=2 class (108 specs including all three initial sets) has **0 gaps**.
This is an exact independent reproduction of lane-2 C4P-005/006.

### 2.2 A prescribed-trajectory CA gap killed by coupled feedback

Our own independent search for a CA context with a prescribed cover gap
found: **rule 56, w=2, h=2, `delay_right_to_left` feedback, trace `none`
at t=0,1, final `site0`** has prescribed trajectory cover optimum
**2 states / 1 bit** vs partition quotient **3 states / 2 bits**
(class profile `[3,2,2]`).  However, exhaustive search over all layered
replacements with class sizes ≤2 per layer (interface outputs ∈ `{0,1,2,3}`
driving `q_{t+1}=right endpoint`, all 8 `(x0,q0)` initial states) finds
**0 coupled-valid replacements**.  This independently reproduces the
phenomenon of lane-3 L3R4-004 (rule 207): a fixed-prescribed-trajectory gap
can be an artifact of not closing the interface loop.  The gap is real in
prescribed semantics and spurious as a coupled CA witness.

### 2.3 Lane-3 rule 6 coupled witness and accounting attack

Independently reproduced from definitions: rule 6, w=2, h=2, ring N=4,
pos=0, `initial_mode=all`, trace `none` both steps, final `parity`.
Exact partition quotient is **class_counts [4,3,2], persistent bits 2**
(independent brute-force partition DP).  Both the transcribed lane-3
`[2,2,2]` replacement and an independent alternative `[2,2,2]` replacement
replay with **0 errors on all 16 initial global configurations**.  Final
parity takes both values, so any replacement needs ≥2 final-layer states;
0 bits is impossible and 1 bit is exact.

**Accounting refutation (AD8-009).**  Lane-3 L3R4-008 reported 11 noninitial
lifting pairs for its chosen replacement, giving compressed standalone +
lifting bits `22 + 11 = 33 > 32` full-state table bits.  Our exhaustive
search over all constant-interface-0 `[2,2,2]` coupled-valid replacements
finds **minimum 9 noninitial lifting pairs**; an explicit valid replacement
has layer lifting sets of sizes 4, 5, 4 (8 noninitial pairs for arbitrary
interface; 9 for constant interface 0), so compressed accounting gives
`22 + 9 = 31 < 32`.  Under the generic interface-table charge it is
`30 + 9 = 39 > 32`, so the lane-3 accounting verdict depends on the chosen
representative and the interface-table convention; the specific claim
"33>32 even with constant interface compressed" is **refuted** for the
witness as a whole.

## 3. h >= 2 response-matched scan

* **Open w=2,h=2, all 256 rules x 100 contexts** (4 boundary alphabets
  `{0,1,2,3}`, `{0}`, `{0,3}`, `{0,1}` x 5 trace modes x 5 final modes):
  - `full_indexed` (mapping initial state + input stream -> response):
    1643 equal groups, **0 cost mismatches**;
  - `tree_multiset` (multiset over initial states of response trees,
    forgetting the initial-state label): 2254 equal groups, **0 cost
    mismatches**;
  - `joint_stream_response_hist` (aggregate histogram, forgets initial
    state): 2153 equal groups, **40 cost mismatch groups**;
  - `flat_response_hist`: 3705 equal groups, **157 cost mismatch groups**.
  Example weak mismatch: rules 66/68, alphabet `{0,1,2,3}`, trace
  `none,none`, final `site0`, profiles `[4,3,2]` (2 bits) vs `[2,2,2]`
  (1 bit).
* **Closed ring N=3,h=2** over 25 mode pairs (trace endpoint mode x final
  ring mode), all 256 rules: 0 cost mismatches for all four signature
  strengths (512/791/791/791 equal groups).
* **Horizon separation examples** (not same-context collapse violations):
  pair 2/253 is full-indexed equal at h=1 (trace none, final parity) but
  has h=2 persistent bits 2 vs 1; pairs 7/11 and 31/47 have equal h=2 tree
  multisets under trace none/final site0 but differ at h=3.
* **Lane-4 check**: our h=2 open counts also reproduce the exact seven-cut
  spectrum collision group count 105/220 (Section 4), consistent with
  lane-4 L4-C2/C3; the weak-histogram model mismatch examples above are the
  adversarial qualification: only initial-state-indexed behavior or tree
  multiset matching gives the nominal collapse.

## 4. Non-frame CA rectangles at (2,2) and (1,3)

Our exact Q seven-cut Gram spectra (sparse Gram compressed to nonzero rows,
SymPy integer characteristic polynomials) reproduce lane-4's group counts
exactly:

| shape | exact-spectrum groups | collision pairs | group size histogram |
|---|---:|---:|---|
| `(2,2)` | 105 | 220 | 2^82, 4^23 |
| `(1,3)` | 26 | 1964 | 2^2, 4^9, 8^7, 16^6, 32^2 |

**Decisive adversarial result:** every one of the **220** pairs at `(2,2)`
and every one of the **1964** pairs at `(1,3)` admits an explicit
**party-local basis permutation** mapping the 4-party support of one tensor
to the other.  We certify each pair by building a spanning-tree permutation
for each collision group (joint 1-WL colour refinement + exact VF2
isomorphism on the party-labelled hypergraph incidence graph) and then
composing/inverting maps and verifying the support equality directly for all
pairs.  Results: `non_equiv_count = 0` at both shapes.

This kills the lane-4 non-frame candidates as **search false negatives**:

* `(2,2)` lane-4 audited pairs 73/133, 74/134, 88/148, 90/150, 91/151,
  94/109 and all 12 non-simple-orbit candidates (including 104/164,
  105/165, 107/167, 121/181, 122/182, 146/161) all have explicit verified
  party-local basis permutations.  Lane-4's bounded search reported
  `equivalent:false` at 22 nodes for 73/133 etc. and a time cap for 90/150;
  our VF2/refinement check finds maps in ~0.02 s each (so those bounded
  results are false negatives, not non-equivalence certificates).
* `(1,3)` all eight lane-4 audited pairs (5/6, 5/9, 5/20, 5/24, 5/65, 5/66,
  5/130, 5/144), including all six time-cap pairs, have explicit verified
  party-local basis permutations; in fact all 1964 pairs in the 26 groups
  are equivalent.
* Conventional descriptors (weight, affineness, image size and output
  histogram digest) are equal for all audited pairs, while composite
  closure and neighbor behaviors differ (recorded per pair in
  `results.json`); this is exactly what a frame-alignment artifact looks
  like under fixed boundaries/neighbors.
* Lane-4's bounded port battery ranks are arithmetically real (we reproduce
  pair 73/133 side ports `L1,R1,F0` ranks **5 vs 6**, and pair 5/20 side
  ports `L0,R0` ranks **2 vs 3**), but individual port-cut ranks are not
  invariant under arbitrary party-local basis permutations mixing wall
  history basis states.  Since every pair is already party-local
  basis-permutation equivalent, port-battery separation cannot establish a
  non-frame invariant; the declared seven-cut spectra are party-cut
  spectra, which are invariant.
* 3-tangle is not applicable: at these shapes the four parties are
  4-party tensors with dims `[16,16,4,4]` and `[64,64,2,2]`; 3-tangle is a
  2x2x2 tripartite pure-state invariant.

**Conclusion:** coverage-limited negative at `(2,2)` and `(1,3)` is
strengthened from lane-4's bounded search to an exact party-local
basis-permutation collapse of all exact-spectrum collision pairs.  Larger
shapes and local GL equivalence outside permutations are not separately
solved; since a permutation is a GL map, the equivalence already suffices.

## 5. Constrained tensor contextual rank

All key lane-5 exact certificates independently reproduced:

* Unrestricted linear formula for all 1,280 `2x2` GF(2) contexts: min rank =
  `rank(W T|_U)`, **0 mismatches**.
* Exhaustive 2x2 support scan (1,280 contexts x 16 supports = **20,480
  cases**): 4,782 infeasible, **72 strict gaps, all nullity 0**, 0
  free-entry gaps.  Within a fixed `(U,W,support)` context, all regions with
  the same target `W T|_U` have the same constrained min rank (**fixed-class
  collapse** holds; the constrained min is a function of the declared
  constraint equations, not of `T`'s other entries).
* Minimal witnesses:
  - 2x2 diagonal: target rank 1, unrestricted lift rank 1 valid, diagonal
    forced to `diag(1,1)` rank 2 (GF(2) and Q).
  - 3x3 sparse with free entry `(2,2)`: target rank 1, nullity 1, both
    feasible completions rank 2.
  - 2x2 Hankel: target row `[0,1]` rank 1, both feasible completions rank 2.
  - Bell local product: unrestricted rank 1, exhaustive 256 local
    `A⊗B` replacements give 6 exact replacements all rank **4**.
  - W-state: flattening rank 2 over GF(2) and Q; CP rank **3** (27 rank-1
    terms, 378 rank-2 pairs exhausted; explicit 3-term decomposition);
    explicit chain MPS bond **2** contraction matches the tensor.
  - Nonlinear OR observation: linear-observation min rank 1; exhaustive 16
    matrices give 6 feasible maps all rank **2**; AND variant gives 2 feasible
    maps both rank 2.
* **Cheap attacks collapse the gaps** (all number-theoretic results above
  are class/declaration-relative, not behavior-equality violations):
  - diagonal: `U=span(e0)`, `W=[1,0]`, or bundling the two coordinates into
    one party all reduce the gap to 0;
  - Bell: product-vector `U` or observing one output coordinate gives local
    min rank **1**; bundling parties gives unrestricted rank 1;
  - OR observation: restricting `U=span(e0)` gives min rank **1**;
  - W-state: bundling parties gives unrestricted flattening rank **2** vs
    CP 3; chain cost 2 vs star CP cost 3 is a declared topology/cost-unit
    contrast, not one scalar.

## 6. Composition / feedback invariance

Independent minimal reproduction of lane-6 L6-C8: region 2-state toggle
(`δ` toggles, `λ` anti-correlated), 2-state strictly causal feedback
environment; conservative E-congruence quotient has **(2 states, 1 bit)**,
a valid one-state replacement exists (coarse external behavior 0,1,0,1...),
and raw-output observation kills the gap (0 valid one-state replacements;
quotient 2/1).  Exhaustive scans: 64 one-state environments **0 gaps**;
256 two-state environments **62 gaps, 50 output-dependent eta, 18
nonconstant-trace gaps**.  An exhaustive 48-machine one-input behavior-equal
pair scan across 3 environments (including a feedback env) found **244**
behavior-equal pairs and **732** quotient checks with **0 mismatches**,
supporting lane-6 C5 in this small domain.  Lane-6 larger witnesses
(C9-C14) were inspected in its notes/results but not independently rerun.

## 7. Operational lane-10 scope note

The lane-10 38-sweep / 8,288-record benchmark and retained-state panels were
not re-executed in this lane; its negative conclusion is consistent with our
independent response-behavior baseline checks (h2 full/tree matching), and
its response-behavior collapse theorem matches our Section 1.  Residual risk
remains on its detailed encoder/interface accounting conventions and large
record counts.

## 8. Open risks and limitations

* All collapse/failure statements are exact over the finite small domains
  stated in the modules; no asymptotic claim.
* Our `(2,2)/(1,3)` negative is exact for all 256 homogeneous elementary
  rules under the declared seven-party-cut spectra and party-local basis
  permutation equivalence.  Heterogeneous cells, other shapes, other cut
  declarations, arbitrary party-local GL beyond permutations, or non-CA
  tensors remain open (though a permutation is already a local GL map).
* Our lane-4 audit read lane-4's committed artifacts/frame-audit pairs, not
  an independently regenerated list of every pair it calls a non-simple-orbit
  candidate; however, we verified every pair in every exact-spectrum
  collision group at both shapes, which is a superset of all such candidates.
* Lane-3 and lane-6 larger claims beyond the explicit witnesses/scans rerun
  here are not independently certified; lane-10 is only spot-checked.
* The constrained-tensor layer uses GF(2) exhaustive checks plus exact
  small Q checks; no general minrank/NP-hardness theorem is proved here.
