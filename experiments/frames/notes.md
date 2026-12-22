# Lane 10: frame/wiring ablation and first open target

All numbers below are produced by `experiments/frames/run_frames.py` and
verified in `tests/test_frames.py`.  Exact integer/GF(2) computations are
marked exact; the only floating-point quantities in the tables are
`log2(7)` and the derived price bounds.  No numerical SVD is used as a
certificate.

## Conventions and what is being priced

- Boolean rules use `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`.
- On an `N`-cycle, `(S u)_i = u_{i+1}` and `(R u)_i = u_{-i}`.
- At scale `t = 2^k`, `N = 3t`; parties are the three contiguous blocks of
  `t` cells, each holding the input and output bits at the same coordinates.
- Output frame `(r,s)` acts on the output vector by `y' = S^s R^r y`
  (`F_{r,s} = S^s R^r F`).  Because the dynamics is translation covariant,
  this is equivalent to choosing a different pairing of the fixed spatial
  blocks with the output window.
- For a graph tensor `T_F = sum_x |x>|Fx>`, the support code is
  `C = {(x,Fx)}` of dimension `N`.  For any party cut `A | A^c`,
  `log2 rank(flattening) = dim proj_A C + dim proj_{A^c} C - N`, and the
  nonzero normalized squared Schmidt coefficients are all equal
  (`1/rank`): the spectrum is flat for every linear graph tensor.  For
  `N=3`, exact integer Gram-matrix checks confirm rank 4 and squared value
  `1/4` on all three party cuts for Rules 90, 102, 170.
- Static free operations: arbitrary invertible local linear maps on each
  party.  They can mix past and future inside a party.  Flattening ranks
  and tensor rank are invariant under local invertibles; normalized spectra
  are not invariant under non-unitary local invertibles, so only the rank
  and flatness of the given representative are reported as canonical.
### Flat-spectrum derivation for linear graph tensors

Let `C` be the support code on party cut `A | B` (`dim C = N`, party
dimensions `n_A,n_B` with `n_A+n_B = 2N`).  The flattening matrix is
`M[a,b] = 1_C(a,b)`.  Let `d_A = dim proj_A C`, `d_B = dim proj_B C`.
The active rows are `proj_A C`; two active rows `a,a'` share a nonzero
column exactly when `(a+a',0) in C`, an equivalence relation with
`2^{d_A+d_B-N}` classes, each of size `2^{N-d_B}`.  Each entry is either
0 or a constant multiplicity `2^{N-d_A}`, so `M M^T` is a block matrix of
all-ones blocks times that multiplicity.  Every nonzero eigenvalue of
`M M^T` is therefore equal to
`lambda = 2^{N-d_A} * 2^{N-d_B} = 2^{2N-d_A-d_B}` with multiplicity
`r = 2^{d_A+d_B-N}`.  After normalizing the graph tensor by `2^{-N/2}`,
the nonzero squared Schmidt coefficients are all `lambda / 2^N = 1/r`,
so the spectrum is flat and the entropy is `log2 r = d_A+d_B-N`.  This
covers every frame and every party cut; only `rank` and flatness, not
individual non-unitary-scaled coefficients, are used as invariants.

- Price of a frame: `log2 tensor rank` of the frame-changed graph tensor.
  Exact tensor rank is known at `t=1` and for GHZ normal forms; for other
  normal forms we report a certified interval `[L,U]`:
  - `L = max(s_A,s_B,s_C)` (flattening-rank lower bound),
  - `U = g + sum(e) - 3*min(e) + min(e)*log2(7)` from the Bravyi-Fattal-
    Gottesman tripartite stabilizer normal form (`g` GHZ triples and `e_ij`
    EPR pairs per edge), using rank 2 for GHZ/EPR and an explicit 7-term
    Strassen decomposition for a triangle of three EPR pairs (`M_2`).
  - The 7-term integer decomposition is verified in `tensors.py` and
    reconstructs both the 2x2 matrix-multiplication tensor and the
    Rule 170 / Rule 102 graph tensor up to local permutations.
  - `M_2` has exact rank 7 (upper bound verified here; lower bound is the
    established 2x2 rank result, source audit pending).  Border rank 7 and
    asymptotic rank `2^omega` are literature values kept separate: only
    `t=1` exact rank and explicit `7^k` upper bounds for `M_2^{tensor k}`
    are used in our certificates.

The fixed lab frame `(r,s)=(0,0)` is one frame among `6t` dihedral frames.
The tables in Section 2 give output translations/reflections zero cost;
Section 3 charges them with explicit nearest-neighbor wiring models.

## 1. Fixed-lab calibration (normalized, no frame changes)

Exact t=1 facts reproduced from definitions:

- Rule 102 -> Rule 170 by local CNOT `(x_i,y_i) -> (x_i, y_i xor x_i)` on
  every party (verified as 64-entry integer array equality).
- Rule 170 is the triangle of three EPR pairs `M_2` (rank <= 7 verified by
  explicit Strassen terms; exact rank 7 cited).
- Rule 90, after local `(x_i,y_i)->(x_i,y_i xor x_i)`, integer Hadamard on
  `x`, and local sign `(-1)^{b_0 p}`, equals
  `4 * sum_{q in {0,1}^2} |q>|q>|q> = 4 * G tensor G` (exact array check).
- All three party-cut flattenings have rank 4 and normalized squared
  spectrum `(1/4,1/4,1/4,1/4)`, entropy 2 bits (exact Gram check).

| t | Rule | lab `g` | lab `e=(AB,BC,CA)` | lab price interval (bits) | past/future entropy |
|---|---|---|---|---|---|
| 1 | 90 | 2 | (0,0,0) | [2, 2] exact rank 4 | 2 |
| 1 | 102 | 0 | (1,1,1) | [2, log2 7=2.807] exact rank 7 (cited lower) | 2 |
| 1 | 170 | 0 | (1,1,1) | [2, log2 7=2.807] exact rank 7 (cited lower) | 3 |
| 2 | 90 | 4 | (0,0,0) | [4, 4] exact | 4 |
| 2 | 102/170 | 0 | (2,2,2) | [4, 2 log2 7=5.615] | 4 / 6 |
| 4 | 90 | 8 | (0,0,0) | [8, 8] exact | 8 |
| 4 | 102/170 | 0 | (4,4,4) | [8, 4 log2 7=11.229] | 8 / 12 |
| 8 | 90 | 16 | (0,0,0) | [16, 16] exact | 16 |
| 8 | 102/170 | 0 | (8,8,8) | [16, 8 log2 7=22.459] | 16 / 24 |

For `t=2^k`, Rule 90 is `2t` global GHZ bits in this normal form; Rule 102
is `t` EPR pairs per edge.  At `t=1` the fixed-lab gap is
`log2 7 - 2 = 0.807` bits; for `t>=2` the lab intervals overlap at their
lower endpoint `2t`, so we do not claim a certified lower gap without a
stronger rank lower bound.

## 2. Ablation A: output translations/reflections at zero cost (normalized)

The enlarged free equivalence allows every dihedral output frame
`(r,s) in {0,1} x Z_{3t}`.  The complete per-frame table is
`results/frame_calibration.csv`; summaries are in
`results/frame_calibration_summary.json`.

### Exact collapse for `t = 2^k`

For every `t=2^k` we verified exactly

`F_90(t) = S^t F_102(t)` (equivalently `T_90` is the output translation by
`t` of `T_102`), so the two rules have the *same set of dihedral frame
profiles*.  For `t=1,2,4,8,16`:

| t | Rule | best-frame normal-form price | worst-frame upper price | set of frame orbits equals? |
|---|---|---|---|---|
| 1 | 90 | [2,2] at (0,0) | 2.807 | yes, Rule 90 = Rule 102 |
| 1 | 102 | [2,2] at (1,0) | 2.807 | yes |
| 1 | 170 | [0,0] at (0,2), product | 2.807 | n/a |
| 2 | 90 | [4,4] at (0,0) | 5.615 | yes |
| 2 | 102 | [4,4] at (1,0) | 5.615 | yes |
| 2 | 170 | [0,0] at (0,4), product | 5.615 | n/a |
| 4 | 90 | [8,8] at (0,0) | 11.229 | yes |
| 4 | 102 | [8,8] at (1,1) | 11.229 | yes |
| 4 | 170 | [0,0] at (0,8), product | 11.229 | n/a |
| 8 | 90 | [16,16] at (0,0) | 22.459 | yes |
| 8 | 102 | [16,16] at (1,1) | 22.459 | yes |
| 8 | 170 | [0,0] at (0,16), product | 22.459 | n/a |
| 16 | 90 | [32,32] at (0,0) | 44.918 | yes |
| 16 | 102 | [32,32] at (1,1) | 44.918 | yes |
| 16 | 170 | [0,0] at (0,32), product | 44.918 | n/a |

Thus with zero-cost output translations/reflections the calibration gap
between Rules 90 and 102 collapses at every tested power of two: both reach
the exact optimum `2t` (`G^{tensor 2t}` has rank `2^{2t}`), while Rule 170
reaches a product tensor (`price 0`) in the frame `s=2t`.  The worst frames
of Rules 90 and 102 have normal form `M_2^{tensor t}`, price interval
`[2t, t log2 7]`.  At `t=1` the same collapse already happens with a single
reflection: `(r=1,s=0)` sends Rule 102 to a `G tensor G` frame.

The price `2t` is optimal for each frame orbit at power-of-two `t` because
the flattening lower bound reaches `2t` on the cheapest frame and cannot be
beaten; the explicit `G^{tensor 2t}` decomposition gives the matching upper
bound.  This is a precise collapse statement for the tuned power-of-two
family, not a claim about generic dynamics.

### Non-power-of-two scales (zero-cost frames)

The collapse is not universal.  Exact frame-optimized price intervals
(`results/ring_rule_scan.json`):

| t | N | Rule 90 optimized | Rule 102 optimized | certified gap? | original dependency graph |
|---|---|---|---|---|---|
| 3 | 9 | [4, 4.807] at (0,4), g=2,e=(1,1,1) | [6,6] exact at (1,1), g=6 | 90 cheaper by >=1.193 bits | connected (18 vertices) |
| 5 | 15 | [10,11.615] | [10,10] exact | none certified | connected |
| 7 | 21 | [10,13.229] at (0,9), g=2,e=(4,4,4) | [14,14] exact | 90 cheaper by >=0.771 bits | connected (42 vertices) |
| 9 | 27 | [18,19.615] | [18,18] exact | none certified | connected |
| 11 | 33 | [22,23.615] | [22,22] exact | none certified | connected |
| 13 | 39 | [14,18.844] at (0,19), g=2,e=(6,6,6) | [26,26] exact | 90 cheaper by >=7.156 bits | connected (78 vertices) |
| 15 | 45 | [26,33.229] | [30,30] exact | none certified | connected |
| 17 | 51 | [34,37.229] | [34,34] exact | none certified | connected |
| 6 | 18 | [8,9.615] | [12,12] exact | 90 cheaper by >=2.385 | two repeated size-18 blocks |
| 12 | 36 | [16,19.229] | [24,24] exact | 90 cheaper by >=4.771 | four repeated size-18 blocks |
| 14 | 42 | [20,26.459] | [28,28] exact | 90 cheaper by >=1.541 | two repeated size-42 blocks |

For every tested `t` (including nonpowers) Rule 102 has a frame
`(r=1,s=1)` with `g=2t, e=0` and exact price `2t`; this is verified up to
`t=18` in the scan (for `t=2^k` it follows from the exact shift relation to
Rule 90).  At `t=5,9,11,15,17` Rule 90 has a frame with lower bound below
`2t` but our elementary upper bound does not certify it below Rule 102's
exact `2t`; these remain open for stronger rank bounds.

## 3. Ablation B: charged nearest-neighbor wiring / causal models

For a frame `(r,s)` the output-wire permutation old site -> new site is
`sigma(j) = ((-1)^r j - s) mod N`.  We define exactly (see `frames.py`):

- `C_hop = sum_j d_cyc(j, sigma(j))`: total cyclic wire-edge traversals for
  routing the `N` output wires.  It is a lower bound on any nearest-neighbor
  routing: one adjacent SWAP moves two wires by one edge, so
  `2 * #SWAP >= C_hop`.
- `C_cut = #{j : block(j) != block(sigma(j))}`: number of output bits that
  change party block; a concrete inter-party communication cost across the
  three spatial cuts.
- `D_lb = max_j d_cyc(j, sigma(j))`: light-cone / parallel-depth lower bound
  for a nearest-neighbor causal circuit of speed 1.
- `C_swap` (translations `r=0`): exact minimum number of adjacent SWAP
  gates on the `N`-cycle for the cyclic rotation by `s`:
  `d(N-d)` with `d=min(s,N-s)`.  Checked by exact BFS for `N<=8`; this is a
  concrete serialized nearest-neighbor wiring cost.  We do not quote exact
  reflection SWAP counts beyond the BFS range; for reflections we report
  `C_hop`, `C_cut`, `D_lb`.

These are different resource types from the log-rank price in bits; we do
not silently add them.  Complete lab/best/worst rows are in
`results/charged_comparison.json`.  Key values:

| t | Rule | fixed lab: price, wiring | best moving frame: price, wiring | worst price |
|---|---|---|---|---|
| 1 | 90 | [2,2], cost 0 | (0,0) [2,2], cost 0 | 2.807 |
| 1 | 102 | [2,2.807], cost 0 | (1,0) [2,2], C_hop=2, C_cut=2, D_lb=1; translation (0,1) has C_hop=3,C_cut=3,C_swap=2 | 2.807 |
| 1 | 170 | [2,2.807], cost 0 | (0,2) [0,0] product, C_hop=3,C_cut=3,D_lb=1,C_swap=2 | 2.807 |
| 2 | 90 | [4,4], cost 0 | (0,0) [4,4], cost 0 | 5.615 |
| 2 | 102 | [4,5.615], cost 0 | (1,0) [4,4], C_hop=8,C_cut=4,D_lb=2; translation (0,2): C_hop=12,C_cut=6,D=2,C_swap=8 | 5.615 |
| 2 | 170 | [4,5.615], cost 0 | (0,4) [0,0], C_hop=12,C_cut=6,D=2,C_swap=8 | 5.615 |
| 3 | 90 | [6,6], cost 0 | (0,4) [4,4.807], C_hop=36,C_cut=9,D=4,C_swap=20 | 7.615 |
| 3 | 102 | [6,8.422], cost 0 | (1,1) [6,6], C_hop=20,C_cut=6,D=4 | 8.422 |
| 3 | 170 | [6,8.422], cost 0 | (0,6) [0,0], C_hop=27,C_cut=9,D=3,C_swap=18 | 8.422 |
| 4 | 102 | [8,11.229], cost 0 | (1,1) [8,8], C_hop=36,C_cut=8,D=5; translation (0,4): C_hop=48,C_cut=12,D=4,C_swap=32 | 11.229 |
| 7 | 90 | [14,18.844], cost 0 | (0,9) [10,13.229], C_hop=189,C_cut=21,D=9,C_swap=108 | 19.651 |
| 7 | 102 | [14,19.651], cost 0 | (1,1) [14,14], C_hop=110,C_cut=14,D=10 | 19.651 |
| 13 | 90 | [26,34.074], cost 0 | (0,19) [14,18.844], C_hop=741,C_cut=39,D=19,C_swap=380 | 36.496 |
| 13 | 102 | [26,36.496], cost 0 | (1,1) [26,26], C_hop=380,C_cut=26,D=19 | 36.496 |

For translation by `t` on `N=3t` (the frame sending Rule 102 to Rule 90 at
`t=2^k`), the exact formulas are `C_hop=3t^2`, `C_cut=3t`, `D_lb=t`,
`C_swap=2t^2`.

### How charging changes the comparison and which frame is appropriate

Charging does not change the static price of a frame; it makes moving-frame
choices expensive.  The operational task decides which frame is relevant:

- **Fixed laboratory frame**: appropriate when output ports are tied to
  fixed hardware/readout blocks, local parties cannot communicate or swap
  wires, or the conversion is one-shot under a unit-cost wiring budget.
  Example: for Rule 102 at `t=1`, the lab upper price is 2.807 bits at zero
  wiring, while the moving reflection frame achieves 2 bits at `C_hop=2`
  (`C_cut=2`, 1 SWAP on the 3-cycle).  Under a 1:1 bookkeeping convention
  `load = price + C_hop`, lab (2.807) beats moving (4.0); under
  `price + C_cut` lab also wins; under `price + SWAP` lab is 2.807 vs
  moving 3.0.  For Rule 170 at `t=1`, moving to the product frame costs 1
  SWAP / `C_cut=3` / `C_hop=3` to save the lab upper price 2.807: moving
  wins under `price+SWAP` (2<2.807) or `price+D_lb` (1<2.807), but loses
  under `price+C_hop` (3>2.807) and `price+C_cut` (3>2.807).  The multi-resource vector is essential;
  no physical exchange rate is claimed.
- **Best moving frame, zero-cost relabeling**: appropriate when output port
  labels are an arbitrary bookkeeping/software choice, when the observer is
  allowed a known spatial relabeling/reflection, or when conversion is
  repeated `M` times and the wiring cost is paid once.  For Rule 102 at
  `t=1`, the optimistic saving is `0.807` bits/use; one reflection
  (`C_hop=2` or 1 SWAP) breaks even after ~2-3 uses under 1:1 conventions.
  At `t=3`, Rule 90's cheap frame saves `1.193` bits over the lab exact 6
  but requires `C_cut=9, D=4, C_swap=20, C_hop=36`, so one-shot lab is
  preferred under all 1:1 conventions while repeated use amortizes it
  (e.g. `C_cut` break-even ~8 uses, `D_lb` ~4, `C_swap` ~17).
- **Worst frame**: appropriate as a minimax/robustness bound when the frame
  offset or orientation is unknown or adversarial (unknown synchronization,
  unknown sensor orientation, distributed port labels).  The worst upper
  prices above are the safe bounds; note the worst static frame is not
  always the lab frame (e.g. Rule 90 `t=3` worst `U=7.615` at `s=1` vs lab
  `6.0`).
- A shift can be expensive in a fixed frame and trivial in a moving frame:
  Rule 170 is `M_2^{tensor t}` in the lab frame (upper `t log2 7` bits) but
  is the product tensor in frame `s=2t`; the cost is moving the entire
  output frame by `t`'s distance (`C_hop=3t^2`, `C_cut=3t`, `D_lb=t`,
  `C_swap=2t^2`).  Which is preferable is exactly the one-shot vs amortized
  and wiring-metric question.

## 4. Observer access: static party grouping vs temporal boundary

Three access models were computed for Rules 90, 102, 170
(`results/observer_access.json`):

1. **Static 3-party grouping** `(x_i,y_i)` per block: local invertibles may
   mix past and future inside a block.  It distinguishes Rule 90 (`g=2t,
   e=0`) from Rule 102/170 (`g=0, e=(t,t,t)`), but Rule 102 and Rule 170
   are locally equivalent via the per-party CNOT `(x_i,y_i)->(x_i,y_i xor x_i)`.
2. **Two-party past|future boundary access**: all inputs form a past party,
   all outputs a future party; local invertibles act separately on past and
   future.  The entropy is `log2 rank(flattening) = rank(F)` over GF(2).
   For every tested `t`, Rules 90 and 102 have the same past/future entropy
   (2 at t=1, 4 at t=2, 8 at t=3, 8 at t=4, 14 at t=5), while Rule 170 has
   full rank `3t` (3,6,9,12,15).  Thus temporal boundary access collapses
   90/102 and separates 170, the complement of the static grouping.
3. **Six-party temporal-boundary or separate past/future registers**
   (`A_in,A_out,B_in,B_out,C_in,C_out`): all 62 cut entropies computed
   exactly.  At `t=1`, mask 7 `{x_A,y_A,x_B}` has entropy 3 (Rule 90), 2
   (Rule 102), 1 (Rule 170); mask 6 `{y_A,x_B}` has entropy 2,2,0; mask 19
   (other block pair) separates 90 from 102 similarly.  Thus labeled
   separate past/future access distinguishes all three rules at `t=1`.
   Caution: the entropy *multiset* of 90 and 102 coincides at `t=1..4`, and
   a permutation of the six registers maps the profile of 90 to 102 at
   `t=1,2,3,4` (e.g. `(0,3,1,4,2,5)` = shifting output blocks by one block
   for powers of two); at `t=5` no such party permutation exists.  So the
   six-party separation at small `t` is not invariant under relabeling of
   the observer's boundary registers; the labeled profile is the relevant
   invariant for a fixed sensor layout.

No single access model is canonical: static site grouping sees
GHZ-vs-EPR-triangle but identifies 102 with 170; past/future flattening
sees output rank but identifies 90 with 102; separated boundary registers
see both, at the cost of forbidding local past-future mixing.  The
operational task (who can mix which registers, and whether block labels are
known) determines which profile is the right one.

## 5. First open target: extensive gap surviving frame optimization with no repeated bounded triples

### Search design

- Exact affine linear radius-one rules: all 16 affine rules were classified;
  affine complements differ only by local output bit flips and have
  identical cut/stabilizer profiles, leaving 8 linear-part classes
  `{0,60,90,102,150,170,204,240}`.  Ring scan: all 8 classes, `t=1..12`.
  Targeted `t=13..18`: rules 60,90,102,150,170.  Open-chain scan:
  `t=1..4`, all 8 classes.  Exact GF(2) packed linear algebra throughout.
- For each rule and frame: `g,e,s`, certified price interval `[L,U]`, and
  wiring costs; dependency graph components of the *original* (unshifted)
  map classify factorization.  A certified frame-optimized gap between A
  and B is `min_frame U(A) < min_frame L(B)`.
- Factorization classes found:
  - `t=2^k`: each of Rules 90/102 has `t` repeated components of size 6
    (the calibration triples; `factorization_class="triple_repeated"`).
  - Even `t=2^a * m` with `m>1` odd: `2^a` repeated components of size
    `6m` (e.g. `t=6 -> ((18,2))`, `t=12 -> ((18,4))`,
    `t=14 -> ((42,2))`); these are repeated bounded blocks but not triples.
  - Odd `t`: single connected component of size `6t` for both Rules 90
    and 102 (`t=3,5,7,9,11,13,15,17`), so no decomposition into triples.
  - Open chain: Rule 90 at `t=3` splits into two components of size 9;
    Rule 102 and Rule 150 at `t=3` are connected.

### Results

Certified connected gaps over the scan (`results/ring_certified_gaps.json`):

| system | t | cheaper vs expensive | certified gap (bits) | notes |
|---|---|---|---|---|
| ring | 3 | 90 vs 102 (also 60,150) | >= 1.193 | smallest; connected 18-vertex graph |
| ring | 7 | 90 vs 102 (also 60,150) | >= 0.771 | connected 42-vertex graph |
| ring | 13 | 90 vs 102,150 | >= 7.156 | connected 78-vertex graph |
| open | 3 | 102 (and 60) vs 150 | >= 0.193 | both connected 18-vertex graphs |

Nonfactorized certified gaps were **not** found at the other scanned
connected scales: `t=5,9,11,15,17` have Rule 90 frame lower bounds equal to
or (for `t=11,15`) below `2t`, but our elementary upper bound is not below
Rule 102's exact `2t`; even `t=6,12,14` show gaps but their original graphs factor into
repeated larger blocks.  No infinite family or scaling law is proved; the
seven-bit gap at `t=13` is an isolated exact instance, not evidence for an
asymptotic exponent.  The first open target therefore remains conditional:
find a nonfactorized family with growing certified gap, or prove a collapse
for all nonfactorized linear rings.

### Smallest robust witness: ring `N=9`, `t=3`, Rule 90 vs Rule 102

- Original dependency graphs: both Rules 90 and 102 have a single connected
  bipartite component of 18 vertices (9 inputs + 9 outputs); they do not
  decompose into repeated three-cell triples (in contrast to `t=2`, where
  both have two size-6 triple components).  Connectivity is invariant under
  output row permutation, so every output frame is also nonfactorized.
- Rule 90 frame `(r=0,s=4)`: exact GF(2) stabilizer counts
  `g=2, e_AB=e_BC=e_CA=1, s_A=s_B=s_C=4`; frame matrix has connected graph.
  Price upper bound: `rank <= rank(G tensor G) * rank(M_2) = 4*7 = 28`,
  hence `log2 price <= 2 + log2 7 = 4.807`.  This uses only the explicit
  7-term Strassen decomposition verified in `tensors.py`; the lower bound is
  `L=4` from flattening rank `2^4=16`.
- Rule 102, over all `18` dihedral output frames: every frame has
  `max(s_A,s_B,s_C)=6`, hence flattening lower bound `2^6=64`, price
  `>= 6` bits; frame `(r=1,s=1)` attains `g=6,e=0,s=(6,6,6)`, an explicit
  `G^{tensor 6}` of rank `64`, so its optimized price is exactly `6`.
- Therefore after optimizing over all translations and reflections,
  `price_opt(Rule 102) = 6` while
  `price_opt(Rule 90) in [4, 4.807]`, a certified gap of at least
  `6 - (2+log2 7) = 1.193` bits.  Under the charged wiring models the
  cheapest Rule 90 frame costs `C_hop=36, C_cut=9, D_lb=4, C_swap=20`; so
  the witness is about static frame-optimized price and does not by itself
  claim an operational win without specifying amortization/which wiring
  cost is charged.
- The fixed lab frame for Rule 90 at `t=3` is `g=6,e=0` (price 6 exact),
  while Rule 102 lab is `[6, 3 log2 7=8.422]`; moving Rule 90 to `s=4`
  creates the certified advantage.
- Open-chain secondary check (`N=9`, `t=3`): Rule 102 and Rule 150 are both
  connected; Rule 102 optimized `[5, 3+log2 7=5.807]` vs Rule 150 exact 6,
  certified gap `>= 3 - log2 7 = 0.193` bits.  Rule 90 open at `t=3`
  factorizes into two size-9 components, so it is not a connected witness.

## 6. Reproduction and files

Commands run from the repository root:

```bash
python3 seed.py
python3 -m pytest -q tests/test_frames.py
python3 experiments/frames/run_frames.py --quick   # ~9 s
python3 experiments/frames/run_frames.py --full    # ~54 s
```

Files:

- `experiments/frames/gf2.py` — packed GF(2) linear algebra and CA matrices.
- `experiments/frames/stabilizer.py` — tripartite stabilizer normal-form
  counts, price bounds, local-Clifford invariance helper.
- `experiments/frames/frames.py` — frame action, wiring/causal cost models,
  frame enumeration/summaries.
- `experiments/frames/tensors.py` — exact integer t=1 tensor identities,
  Strassen rank-7 decomposition, flat-spectrum checks.
- `experiments/frames/observer.py` — past/future and six-party boundary
  profiles.
- `experiments/frames/search.py` — affine-rule scans, certified gap finder.
- `experiments/frames/run_frames.py` — reproducible table generator.
- `experiments/frames/results/` — generated CSV/JSON and SHA-256 manifest.

## 7. Residual risks and open questions

- The normal-form `g,e` counts are local-Clifford invariants; tensor rank
  bounds are intervals for general characters.  The witness upper bound
  uses only an explicit 7-term decomposition, so the Rule 90 vs 102 gap is
  safe under any stronger lower bound for Rule 102; the Rule 102 exact
  `2t` value at nonpowers and the `M_2^{tensor t}` rank for `t>=2` are not
  claimed beyond the tested ranges / elementary bounds.
- `M_2` exact rank 7 lower bound, border rank 7, and asymptotic rank
  `2^omega` are literature facts not re-proved here; the source audit lane
  owns exact version/theorem checks.  No new matrix-multiplication algorithm
  or CA runtime bound is claimed.
- The charged costs are defined wire/cut/depth lower bounds or exact SWAP
  counts for translations; they are not added to bit prices as if the units
  were physically comparable.  Break-even statements are bookkeeping
  conventions explicitly labeled as such.
- Open-chain frame search uses the same dihedral output port relabelings as
  the ring (including wrap-around permutations); open-chain nearest-neighbor
  wiring costs are not separately defined here.
- The extensive-gap search is exact only for the listed small `t`; the
  elementary upper bound `7^k` is loose for `M_2^{tensor k}` and known
  stronger matrix-multiplication rank bounds could change the open
  `t=5,9,11,15,17` entries.  A single counterexample settles only its case;
  no exponent or universality conclusion is drawn.

## 8. Round-2 corrections from independent replication

- The `N=9,t=3` witness's party-cut `s=4` means `log2` flattening rank; the
  actual flattening matrix rank is **16**.  The lab cuts have rank 64.
- Rule 90 frame `(0,4)` is locally `diag_4 tensor M_2` (four copies of `M_2`);
  its 28-term explicit decomposition is optimal under the Alder-Strassen bound
  `2*dim(A)-t(A)`, giving exact rank 28 (conditional on that standard theorem)
  and closing the dihedral price to `log2 28`.  Rule 102's optimized frame is
  `diag_64` with exact rank 64, so the exact dihedral gap is
  `log2(64/28) = log2(16/7) = 1.192645...` bits (the original certified
  upper/lower gap `6-(2+log2 7)` is the same number without needing the lower
  theorem for the exactness of the minimum).
- Under all 1680 permutations of output bits into the three party blocks,
  Rule 90 stays at rank 28 while Rule 102 reaches rank 56 (8 copies of `M_2`),
  shrinking the exact gap to `1` bit (conditional on Alder-Strassen for the
  lower side); fixed lab gives a certified gap `>= log2(127)-6 = 0.9887` bits.
- The `N=9,t=3` witness is connected in the original cell-dependency graph but
  algebraically decomposes into bounded `t=1` normal-form factors under local
  Clifford/invertible equivalence (`Rule90(0,4) = Rule90 t=1 tensor M_2 tensor
  |0>^2`).  It is therefore **not** irreducible in the strong sense required
  for an extensive nonfactorized family.
- Arbitrary port rebundling refutes invariance: residue-orbit bundling
  `{0,3,6},{1,4,7},{2,5,8}` makes both rules reach `[6,6]`; bundling
  `{0,4,8},{1,5,6},{2,3,7}` reverses the ordering.  The gap is relative to the
  declared contiguous 3-block port grouping and the chosen frame/relabeling
  group, not a bare dependency-graph invariant.  Charged one-shot wiring also
  favors the fixed lab frame under 1:1 additive conventions.
