# Lane 4 — Round 4: h>=2 response-matched scan and non-frame CA rectangles

Status labels: **proved** (exact finite certificate over the declared finite
domain), **independently reproduced** (cross-checked against stored artifacts),
**numerically supported**, **conjectural**, **refuted**, **coverage-limited
negative** (exhaustive only over the stated finite domain and caps). All ranks
and Gram spectra are exact over `Q` (SymPy exact integer characteristic
polynomial of the smaller-side Gram matrix; rank = largest index of a nonzero
coefficient). GF(2) transfer ranks are exact bit-row ranks. Decimal entropies
are descriptive only; equality tests use exact output histograms and preimage
multisets.

## Reproduction

```bash
PYTHONPATH=. python3 -m experiments.context4_scan.run_checks   # ~94 s; writes data/results.json
python3 -m pytest -q tests/test_context4_scan.py              # 8 passed
```

Artifacts and hashes:

- `experiments/context4_scan/data/results.json` SHA-256
  `4324c9f07f3512066cff3fe24ac824391a8226f9d94d429ea418070155db0bf4`
- `exact.py` `506a2df1a31410ffbcdade761db10a3fca8a94b9a537a723184c24a5c94fe50f`
- `h2_scan.py` `fcae72ce957d4b918b95f8b932fa2e89fbe167f7ef32c2697ecdca451816ae15`
- `rect_search.py` `7d78a01b33da489db09f97bef5e11b951ec52c7ae2f5fdd6e66837a0b5b113cf`
- `run_checks.py` `fa1c8e37b1d43333eec617d6554e410159e07aef97935dabad3e0c90c58a9bd4`
- Lane-2 input JSON SHA-256s are recorded in `results.json["source_sha256"]`.
  All spectra/rank-profile/closure/neighbor tables are deterministic.

## 0. Conventions and exactness scope

- **Open rectangle** `(w,h)`: ports `I(w), L(h), R(h), F(w), LT(h), RT(h)`;
  parties `left_wall=(L,LT)` (basis `L | (LT<<h)`), `right_wall=(R,RT)`
  (basis `R | (RT<<h)`), `bottom=I`, `top=F`. The tensor is the exact 0/1
  indicator of the deterministic relation `(I,L,R)->(F,LT,RT)`. Seven
  four-party cuts are the declared cuts; at `(2,2)` party dimensions are
  `(16,16,4,4)` and at `(1,3)` `(64,64,2,2)`.
- **Ring spacetime graph tensor** at `N=3`, horizon `h`: one party per cell
  with local basis `x_i^0 | x_i^1<<1 | ... | x_i^h<<h` (dimension `2^(h+1)`)
  and the `2^N` deterministic trajectory entries. At `h=1` this recovers the
  Round-3 one-step graph tensor with parties `(x_i,y_i)` (regression-checked:
  rules 102/170 party ranks 4, charpoly `[1,-8,24,-32,16]`).
- **Individual port-cut battery**: all bipartitions of single boundary ports up
  to complement whose smaller side has at most 3 ports. Coverage is 298/2047
  at `(2,2)` and 469/8191 at `(1,3)`; it is a bounded battery, not the full
  port-cut vector.
- **h>=2 quotient costs**: use the shared exact quotient implementation
  `experiments.contextual_ca.core.min_contextual_quotient` (unique backward
  refinement for total contexts; exact partition DP for partial coupled
  contexts), and every computed entry was verified by full trajectory rollout
  (`verified=true`). This is a cross-check against lane-2 JSON, not an
  independent reimplementation of the quotient core.
- **Response matching**: full initial-state-indexed response function
  histogram under the declared context observation. Open responses map every
  allowed boundary input stream to the complete observed output sequence
  `(trace_t)_{t<h}, final_h`; closed-ring responses are observed output
  sequences; embedded-ring responses include boundary inputs and block
  trace/final output, indexed by all `2^N` global initial states.

## 1. Goal A — exact h=2 scans with response-distribution matching

### 1.1 Cross-check against lane-2 h=2 data

Recomputing all lane-2 `w=2,h=2` tables (5 boundary alphabets, 256 rules),
`periodic_homogeneous_ring_N3_all` (256 entries), and closed-ring `N=3,h=2`
(7 observation modes, 1792 entries): **3,328 entries checked, 0 mismatches**
(`results.json["lane2_h2_reproduction"]`). Entry fields compared exactly:
`(pb, mcc, cc, method, opt)`.

### 1.2 Open block `w=2,h=2` (all 256 rules)

- Exact seven-cut spectra collapse the 256 rules to **105 distinct signatures,
  105 collision groups (82 groups of size 2, 23 of size 4), 220 pairs**
  (`spectra_table_sha256` in results).
- Contexts (33): 5 boundary alphabets (`alpha_0_1_2_3`, `alpha_0`, `alpha_0_3`,
  `alpha_1_2`, `alpha_0_1`) at default trace+final; 27 observation
  restrictions (9 open observation modes × bases `free_all`, `zero`,
  `alpha_0_3`); one embedded homogeneous ring `N=3` block `w=2` default
  trace+final.
- Collision-pair scan: **198/220 pairs have some cost difference; 152/220
  have a persistent-bit difference; 0 pairs with a cost difference have equal
  full response histogram** (`response_matched_but_cost_diff_count=0`).
  `pb_response_matched_but_cost_diff_count=0`.
- All-256 structural scan in every context: **0 response-histogram classes
  contain rules with different costs**; **0 predicted class-count mismatches**
  (residual support derived from the response functions matched the actual
  quotient class counts in all open contexts).
- **Correction/qualification verified:** equality of response **support
  size** alone is far too weak: 1,127 collision-pair/context instances have
  a cost difference with equal response support size. Full histogram matching
  is required, not just output support cardinality.

### 1.3 Closed/embedded ring `N=3,h=2`

- Spacetime graph tensor cut spectra: **25 distinct signatures, 25 groups,
  2,204 collision pairs** (sizes 2..40).
- Closed-ring contexts: 8 observation modes (`full`, `parity`, `site0`,
  `ends`, `final_full`, `final_parity`, `ends+final_full`, `empty`).
- Collision-pair scan over the 8 closed-ring contexts: **1,760/2,204 pairs
  have some cost difference; 1,368 have a persistent-bit difference; 0 have
  a cost difference with equal full response histogram**.
- All-256 structural check over closed-ring and embedded-ring contexts:
  **0 response-histogram equal-cost mismatches**; closed-ring predicted
  class counts matched in all 8 modes.

### 1.4 Structural expectation

For a **total-input context** (all reachable layer-`t` states exercise the
same input alphabet and transitions are total), the layer-`t` quotient classes
are exactly the distinct residual behaviors of reachable states. The support
of the full initial-state-indexed response functions determines every residual
set (restrict each full response function to every length-`t` prefix), so
equal response histograms imply equal class-count profiles at every layer.
Proof: if two rules have the same histogram, their response-function supports
agree; the residual set at layer `t` is a function of that support; hence
every class count agrees. This was verified computationally with 0 mismatches
on all total contexts at h=2/h=3.

**Partial coupled contexts** (state-dependent exercised input availability,
flagged `total_transitions=False` on some rules) are **not** covered by that
argument. The embedded-ring context (`N=3`, block `w=2`, default trace+final)
is partial for some rules. In the declared domain its all-256 response-matched
scan found **0** cost mismatches; the structural theorem for general partial
contexts remains open rather than assumed.

## 2. Goal A — targeted h=3

- **Closed ring N=3,h=3**: exact spacetime cut spectra for all 256 rules:
  **23 distinct signatures, 23 groups, 2,620 pairs** (sizes 2..44). Eight
  closed-ring modes scanned: **2,192 pairs have a cost difference; 0
  response-matched cost differences; 0 structural all-256 mismatches; 0
  predicted class-count mismatches**.
- **Open block w=2,h=3 (selected rules)**: exact seven-cut spectra computed
  for the 26 selected rules `{0,1,5,6,18,22,26,30,33,37,45,57,71,75,90,91,
  102,108,123,135,150,151,170,183,204,255}`: **5 exact groups, 20 pairs**.
  Contexts: 5 boundary alphabets + embedded ring (`N=3,w=2`), default
  trace+final. **18 pairs have a cost difference; 0 response-matched cost
  differences.** All-256 response/cost structural scan over these 6 open
  contexts: **0 mismatches; 0 predicted class-count mismatches**.
- Coverage limit: open `w=2,h=3` cut collision groups are **not** enumerated
  for all 256 rules; only the selected 26 (chosen from named h=2 witnesses and
  collision-group representatives). Feedback contexts and observation
  restrictions are not scanned at h=3.

## 3. Goal B — bounded non-frame CA-rectangle search

### 3.1 Shape `(2,2)`

- Exact seven-cut spectra for all 256 rules: **105 distinct signatures, 105
  collision groups, 220 pairs** (82 size 2, 23 size 4). Every collision pair
  differs in closure behavior under all four `E_g` (`zero,one,id,not`) and in
  neighbor behavior for all five neighbor rules `{0,51,90,170,204}` (220/220).
- **44/220 pairs have identical conventional invariants** (weight, affine,
  linear, GF(2) linear-part rank, AGL(3,2) representative, exact relation
  output histogram/digest, preimage multiset, bijectivity) and different
  composite behavior. **12 of these are not related by the simple
  reflection / input-bit-flip / dual orbit** (rule-level dialect symmetries).
- Bounded party-local basis-permutation audit (node limit 10,000, time limit
  0.5 s) on the first 6 non-simple-orbit candidates: 5 exhaustively have
  **no party-local basis permutation** (nodes 22–25), 1 pair (90,150) hit the
  time cap after 2,256 nodes.
- Bounded port battery (298/2047 cuts) on 4 non-frame survivors **(73,133),
  (74,134), (88,148), (90,150)** separates all four; e.g. 90/150 differ at
  cut mask 273, side ports `(I0,R0,LT0)` vs rest with exact ranks **2 vs 4**
  (cut mask index 104 in the filtered battery).
- **No certified non-frame witness; no unresolved port-equal candidate.**
  Three non-frame survivors were not port-audited because the battery cap is
  4 pairs; their party-basis audit was exhaustive-false, but no port-cut
  equality claim is made for them.

### 3.2 Shape `(1,3)`

- Exact seven-cut spectra for all 256 rules: **26 distinct signatures, 26
  collision groups, 1,964 pairs** (sizes: 2 groups of 2, 9 of 4, 7 of 8,
  6 of 16, 2 of 32). Every pair differs in all four closure behaviors and all
  five neighbor behaviors.
- **666/1,964 pairs have identical conventional invariants** and composite
  differences; **363 are not in the same simple reflection/bit-flip/dual
  orbit**.
- Bounded frame audit (node limit 10,000, time limit 0.5 s) on 8 candidates:
  - **(5,6) and (5,9) have explicit verified party-local basis-permutation
    witnesses** (63 nodes; full permutations stored in results; applying the
    stored permutation maps the rule-5 support exactly to rule-6 support).
  - The other 6 pairs (5,20), (5,24), (5,65), (5,66), (5,130), (5,144) hit
    the 0.5 s time cap (4,500–4,900 nodes).
- Bounded port battery (469/8191 cuts) on the first 4 non-frame survivors
  (5,20), (5,24), (5,65), (5,66) separates all four at a single cut: mask 18
  with side ports `(L0,R0)`, exact ranks **2 vs 3**.
- **No certified non-frame witness; no unresolved port-equal candidate.**

### 3.3 Invariants and 3-tangle scope

Audited conventional invariants: truth-table weight, affine/linear,
GF(2) linear-part rank, exact relation output image size/histogram,
preimage multiset, bijectivity, AGL(3,2) representative, simple orbit under
spatial reflection, input bit flips and output dual, all seven exact Gram
spectra, closure/neighbor behavior. 3-tangle is defined for 2×2×2 tripartite
pure states; it is **not applicable** to these four-party rectangle tensors
(party dimensions `(16,16,4,4)` and `(64,64,2,2)`), and this is recorded in
`coverage.three_tangle`. Arbitrary party-local GL/SLOCC equivalence is not
decided by the bounded permutation audit; the search is a coverage-limited
negative, not a theorem that no such witness exists at these or larger shapes.

## 4. Open risks and limits

1. Port-cut battery covers only bipartitions with smaller side ≤3 ports
   (298/2047 at (2,2), 469/8191 at (1,3)); non-audited survivors remain
   possible despite the audited separations.
2. Frame audit has explicit node/time caps; 1 pair at (2,2) and 6 pairs at
   (1,3) hit the time cap. Exhaustive-false results are bounded by the small
   search tree recorded in results; GL/SLOCC equivalence is not solved.
3. Open `h=3` cut collision groups are computed for 26 selected rules only;
   h=3 omits observation restrictions and feedback contexts.
4. Partial-context response collapse is empirically unrefuted (0 mismatches)
   at h=2/h=3 in the declared scans, but no general partial-context theorem is
   claimed.
5. Costs use the shared lane-2 quotient core (rollout-verified and matched
   lane-2 h=2 JSON on 3,328 entries); this lane did not independently
   reimplement the quotient algorithm as lane 7 did for h=1.
