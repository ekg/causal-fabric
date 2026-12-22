# Lane 3 round 2 — audit of lane 10's N=9, t=3 frame witness

Scope: independent geometry/restriction audit of lane 10's smallest
frame-optimized Rule 90 vs Rule 102 witness at ring size `N=9`, time `t=3`.
All computations here are independent of lane 10's code (own GF(2) linear
algebra, graph-code normal-form counts, frame enumeration, exact rational
tensor flattenings). Results are exact integer/rational except where a decimal
value is explicitly shown for `log2`; no numerical rank/SVD is used.
Files: `experiments/geometry/round2.py`, `tests/test_geometry_round2.py`,
`experiments/geometry/run_round2_checks.py`; Lean arithmetic lemmas added to
`proofs/lean/Geometry.lean`.

## 1. Verified counts, cuts and connectivity from definitions

Using the rule convention `f_r(l,c,h) = (r >> (4l+2c+h)) & 1` and three
consecutive party blocks of `t=3` cells (6 local bits per party), we independently
built the `N=9` one-step matrices of Rules 90 and 102, raised them to the third
power over GF(2), and checked every basis column against direct three-step
simulation. Then we computed the graph-tensor support code `C` (dimension 9 in
`GF(2)^{18}`), the stabilizer generator space `L = C x C^perp`, and the
Bravyi-Fattal-Gottesman counts. Results match lane 10 exactly:

| map / frame | `g` | `e=(AB,BC,CA)` | `s=(A,B,C)` | exact party-cut rank | flat normalized spectrum |
|---|---:|---|---|---|---|
| Rule 90 lab `(0,0)` | 6 | (0,0,0) | (6,6,6) | 64 (log2 6) each | `1/64` each (64 values, sum 1) |
| Rule 90 frame `(0,4)` | 2 | (1,1,1) | (4,4,4) | 16 (log2 4) each | `1/16` each |
| Rule 102 lab `(0,0)` | 0 | (3,3,3) | (6,6,6) | 64 (log2 6) each | `1/64` each |
| Rule 102 frame `(1,1)` | 6 | (0,0,0) | (6,6,6) | 64 (log2 6) each | `1/64` each |

For Rule 90 `(0,4)` and Rule 102 `(1,1)` we also built the actual 512-entry
graph tensor and computed its party flattenings directly over Q:
- Rule 90 `(0,4)`: every party cut has rank **16**, flat normalized squared
  spectrum `1/16` (projector relation `G^2 = 32 G` on the unnormalized Gram,
  trace 512).  Lane 10's phrase "cut rank 4" means `log2 rank = 4`; the actual
  flattening rank is `2^4 = 16`.  The lane-10 price lower bound `L=4` is the
  log2 flattening rank, not a rank of 4.
- Rule 90 lab and Rule 102 lab: every party cut has rank **64**, flat
  normalized squared spectrum `1/64`.
- The frame-cost arithmetic agrees with lane 10: for Rule 90 `(r=0,s=4)` on
  `N=9`, `C_hop=36`, `C_cut=9`, `D_lb=4`, `C_swap=4*(9-4)=20`.
- Original dependency graphs of both lab maps are one connected bipartite
  component on 18 vertices; output row permutation preserves connectivity, so
  `(0,4)` is also connected and not a block decomposition into repeated
  bounded-size triples.

Lean arithmetic checks the witness counts/prices and rank ratios in
`proofs/lean/Geometry.lean` (round-2 lemmas).

## 2. Alder-Strassen correction and exact rank of the Rule 90 frame (0,4)

An important audit correction: in round 1 we wrote the Alder-Strassen bound for
matrix multiplication as `2 n^2 - n` (`2*4^t - 2^t`).  That was wrong.  Alder-
Strassen states, for a finite-dimensional algebra `A`,
`rank(A) >= 2 dim A - t(A)` with `t(A)` the number of maximal two-sided
ideals.  For `M_n(C)`: `dim = n^2`, `t = 1`, so the bound is
`2 n^2 - 1` (`M_2`: 7; `M_4`: 31; `M_8`: 127).  The value `2n^2 - n` is the
separate border-rank lower bound of Landsberg-Ottaviani.  We corrected
`ranks.py`, `notes.md`, and `claims.tsv` in this worktree.

### Exact rank of `diag_4 tensor M_2`

Rule 90 frame `(0,4)` has counts `g=2`, `e=(1,1,1)`.  By the tripartite
stabilizer normal-form classification this tensor is (up to local invertibles
and local ancillas) locally equivalent to

```
diag_4 tensor M_2 = direct_sum_{q=0}^{3} M_2,
```

where `M_2 = <2,2,2>` is the 2x2 matrix multiplication tensor.  Under the
standard identification of `M_2` with multiplication in `M_2(C)`, the direct
sum of 4 copies is the multiplication tensor of the algebra
`A = M_2(C)^{direct sum 4}`: `dim A = 4*4 = 16`, and `t(A) = 4` maximal
two-sided ideals.  Alder-Strassen gives

```
rank(A) >= 2*16 - 4 = 28.
```

The upper bound is also 28: take 4 blocks, each a Strassen 7-term
decomposition.  We verified the explicit 28-term decomposition reconstructs
the 32-entry normal-form tensor exactly (`normal_form_g1_rank_terms(2)` and
`reconstruct_rank_terms`), and similarly the 56-term decomposition for 8 blocks
(`g=3,e=(1,1,1)`).  Therefore, conditional on the standard Alder-Strassen
theorem (source audit to pin exact citation/hypotheses), the Rule 90 frame
`(0,4)` tensor has **exact tensor rank 28** and exact shared-diagonal cost
`log2 28 = 2 + log2 7 = 4.807354922...` bits.

Consequences for the follow-up questions:
- **No cheaper local construction/lower upper bound**: 28 is optimal; a
  decomposition with fewer than 28 terms would contradict Alder-Strassen.
  Lane 10's upper `4.807` cannot be lowered.
- **Higher lower bound / restriction**: the lane-10 lower bound 4 (flattening
  rank 16) is improved to `log2 28 = 4.807` (rank 28).  No restriction can
  prove a higher lower bound than the exact rank upper 28; in particular a
  restriction to `M_4 = <4,4,4>` is impossible because its Alder-Strassen lower
  bound is `2*16 - 1 = 31 > 28`.  Explicit restrictions we verified are
  `diag_4 tensor M_2 -> M_2` (fix `q=0`; rank 7, lower price log2 7~2.807) and
  `diag_4 tensor M_2 -> diag_8` (project each `M_2` to one GHZ bit; 3 GHZ bits,
  lower price 3).  Both are weaker than 28; there is no cheaper target that
  raises the bound.

Note: the exact-rank conclusion depends on the cited Alder-Strassen theorem,
not an independent formalization.  The explicit 28-term construction and the
normal-form identification are exact local checks.

## 3. Exact prices and gap across allowed frame / port-relabeling conventions

We audited three natural port-relabeling sets, all with static local invertible
maps allowed (these preserve tensor rank and flattening ranks):

| setting | Rule 90 minimum | Rule 102 minimum | exact / certified gap |
|---|---|---|---|
| fixed lab, local invertible maps only (no cross-party port movement) | exact rank 64, `log2=6` (`g=6,e=0`) | `M_8`, rank in `[127,343]`, `log2 in [6.9887,8.4221]` | >= `log2(127)-6 = 0.988685` bits |
| lane-10 dihedral output frames `(r,s)`, 18 frames | exact rank 28 at `(0,4)` and `(0,5)`, `log2=4.807355` | exact rank 64 at `(1,1),(1,4),(1,7)`, `log2=6` | exact `log2(64/28)=log2(16/7)=1.192645` bits |
| arbitrary permutations of the 9 output bits into the three labeled blocks of 3, 1680 assignments | exact rank 28 (same profile, 2 assignments); all other profiles have flattening `s` with max >=5 -> rank >=32 | exact rank 56 at `g=3,e=(1,1,1)` (12 assignments); all other profiles have max(s)=6 -> rank >=64 | exact `log2(56/28)=1` bit |

Details of the arbitrary-permutation audit:
- The 1680 assignments are `9!/(3!)^3`; input blocks stay fixed, and output
  bits are assigned to party blocks (ordering within a party is irrelevant to
  normal-form counts).  This strictly contains the 18 dihedral frames.
- Rule 90's only profiles with max(s)=4 are the two assignments equivalent to
  dihedral frames `(0,4)/(0,5)`, with exact rank 28; all other profiles have
  flattening lower bound at least 32.  Thus Rule 90's optimized exact rank is
  still 28.
- Rule 102 has 12 non-dihedral assignments with profile `g=3,e=(1,1,1)`,
  `s=(5,5,5)`, i.e. `diag_8 tensor M_2 =` 8 copies of `M_2` = multiplication
  tensor of `M_2(C)^{direct sum 8}`.  Explicit decomposition gives 56 terms;
  Alder-Strassen gives `2*32-8=56`, so exact rank 56.  All other Rule 102
  profiles have `s` max 6, hence rank >=64.  Therefore arbitrary output bit
  permutations give exact gap `log2(56/28)=1` bit.

Implications for "robust to allowed operations and port relabeling":
- Under static local invertible operations on fixed parties, the rank invariant
  is preserved; fixed-lab gap is positive (`>=0.988685` bits, using the cited
  Alder-Strassen bound for `M_8`; exact rank of `M_8` is not known, so the gap
  could be larger).
- Under lane-10 dihedral frames, the exact gap is 1.192645 bits (and lane 10's
  `6 - (2+log2 7)` lower bound itself did not require Alder-Strassen: Rule 90
  upper 28 is explicit, Rule 102 lower 6 is exact flattening rank 64).
- Under the larger zero-cost group of all output-bit permutations across party
  blocks, the exact gap survives but shrinks to exactly 1 bit; lane 10's
  1.193 is therefore specific to the dihedral subgroup, not to all port
  relabelings.
- Port relabeling restricted to within-party local permutations is a local
  invertible operation and does not change the fixed-lab gap.
- Not audited: arbitrary linear mixing of output bits across parties (not a
  permutation/local operation), or simultaneous arbitrary relabeling of both
  input and output ports across parties.  Those are larger nonlocal frame
  choices and would need an explicit operational definition; no claim is made.
- Charged wiring: lane 10's frame `(0,4)` has `C_hop=36, C_cut=9, D_lb=4,
  C_swap=20`; a one-shot frame move is expensive if wiring is charged.  The
  static price gap only becomes an operational advantage when port relabeling
  is free/amortized or when a task explicitly includes choosing the frame.

## 4. Tripod/Euclidean prices and what follows beyond g

Exact price values on normal-form counts (`s=2 sum e+3g`; Euclidean unit-arm
tripod with leaf distances 2 has price `2 sum e + 3g = s_sum`; reported tripod
price `2 sum e + (8/3)g = s_sum - g/3`):

| tensor / frame | `g` | `e` | `s_sum` | Euclidean price (unit arm) | Euclidean normalized (/3) | tripod price | tripod normalized (/8/3) | exact rank log2 |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Rule 90 frame `(0,4)` | 2 | (1,1,1) | 12 | 12 | 4 | 34/3 | 17/4=4.25 | log2 28=4.8074 |
| Rule 102 frame `(1,1)` | 6 | (0,0,0) | 18 | 18 | 6 | 16 | 6 | 6 |
| Rule 102 arbitrary-perm min | 3 | (1,1,1) | 15 | 15 | 5 | 14 | 21/4=5.25 | log2 56=5.8074 |
| Rule 90 lab | 6 | (0,0,0) | 18 | 18 | 6 | 16 | 6 | 6 |
| Rule 102 lab | 0 | (3,3,3) | 18 | 18 | 6 | 18 | 27/4=6.75 | in [log2 127, log2 343] |

Observations:
- For Rule 90 `(0,4)` the geometric prices give **weaker lower bounds** than
  exact rank: Euclidean normalized 4 and tripod normalized 17/4=4.25 are both
  below log2 28=4.8074.  They are functions only of the normal-form counts;
  once `g,e` are known they add no independent numerical prediction.
- For the fixed-lab calibration pair, both rules have identical local entropies
  `s=(6,6,6)` and exhibit the negative control: Euclidean price is 18 for both.
  Tripod price distinguishes them (`16` vs `18`; normalized `6` vs `27/4`),
  and exact rank separates them (`64` vs at least `127`), showing again that
  Euclidean geometry cannot see the difference while a non-Euclidean spectral
  point or rank can.
- For rule 90 `(0,4)` vs Rule 102 optimized `(1,1)`, both prices are monotone
  obstruction certificates in the direction Rule 90 -> Rule 102:
  tripod raw `34/3 < 16` (normalized `17/4 < 6`), Euclidean raw `12 < 18`
  (normalized `4 < 6`).  A monotone price inequality obstructs conversion; it
  is not a protocol and does not by itself prove the cheaper-side upper bound.
  The actual conversion-cost gap comes from tensor rank: explicit 28-term
  construction gives `log2 28` upper for Rule 90, while Rule 102's dihedral
  minimum is exact rank 64 (and arbitrary-perm min exact 56).
- Beyond `g`: on tripartite stabilizer tensors the tripod price is exactly
  `s_sum - g/3`, so it is algebraically determined by counts; its operational
  content is a monotone obstruction and a lower bound on shared resources, not
  an independent complexity predictor.  The sharp finite witness gap requires
  rank bounds/constructions (here Alder-Strassen + Strassen blocks), and any
  operational interpretation must specify the free frame/port group and how
  wiring is charged.  This is a static tensor-conversion statement, not a
  causal CA runtime bound or a new matrix multiplication algorithm.

## 5. What would be needed for an extensive family

A single tuned `N=9,t=3` witness cannot establish generic or asymptotic
behaviour.  To claim an extensive family surviving frame optimization with no
repeated bounded-size triples, one needs:

1. An infinite sequence of scales/sizes (e.g., non-power-of-two `t` or open
   aspect ratios) with a proof that the original dependency graph is connected
   / not decomposable into repeated bounded-size triples for every member.
2. Exact or certified normal-form counts and rank lower bounds for each member
   strong enough to certify the optimized gap across the allowed frame/port
   group.  Flattening ranks alone are weak; Alder-Strassen is tight only for
   small simple blocks (`k=0,1`) and leaves a gap for larger `k`; one needs a
   growing rank family or a proven price functional valid on general tensors,
   with exact/border/asymptotic rank kept separate and parameterized by omega.
3. Robustness analysis over the full allowed frame group (dihedral vs all port
   permutations vs local-only) and a charged nearest-neighbor/causal wiring
   model, showing the gap survives when frames are not free (or an explicit
   amortized/operational task where free frame relabeling is justified).
4. An explicit protocol/construction on the cheap side and an operational task
   where the gap yields a measured or proven advantage, with a checker and
   resource accounting; and a demonstration that the gap is not algebraically
   determined by `g`/local entropies alone.

Current status: only isolated connected instances (`t=3,7,13` in lane 10's
finite scan); `t=2^k` collapses under frames and factorizes into repeated
triples; no monotone scaling law or infinite nonfactorized family is
established.  Round-2 audit therefore strengthens the `t=3` witness (exact
rank 28, exact gap 1.193 dihedral / 1.0 arbitrary output permutations /
>=0.9887 fixed lab) but does not change the "no extensive family yet"
conclusion.

## 6. Reproduction

From repository root:

```bash
python3 -m pytest -q tests/test_geometry.py tests/test_geometry_round2.py
python3 -m experiments.geometry.run_round2_checks
cd proofs/lean && lake build
```

Observed: round-1 tests 25 passed; round-2 tests 8 passed; Lean build passes;
`run_round2_checks` prints the deterministic summary.

## 7. Open risks

1. **Alder-Strassen citation**: exact rank 28/56/7/127 bounds are conditional
   on the standard Alder-Strassen theorem for algebra multiplication tensors
   (and on the local normal-form identification).  Lane 4 should pin the exact
   theorem, field hypotheses, and relation to border-rank bounds.  Without
   Alder-Strassen, the dihedral gap `1.193` is still certified by explicit
   Rule-90 upper 28 and Rule-102 exact lower 64; the arbitrary-permutation
   exact gap 1.0 and fixed-lab gap 0.9887 rely on Alder-Strassen lower bounds.
2. **Frame/port group scope**: lane 10 optimizes only dihedral output frames.
   Allowing all 1680 output-bit partitions changes the exact gap to 1 bit;
   arbitrary linear mixing across parties or simultaneous input+output port
   relabeling is not audited and could change it further.  The operational
   claim must state which frame group is free.
3. **Wiring charges**: lane 10's frame `(0,4)` has nontrivial `C_hop=36`,
   `C_cut=9`, `D_lb=4`, `C_swap=20`; no scalar exchange rate between wiring
   and bits is established, so charged one-shot advantage is not claimed.
4. **Normal-form theorem**: local equivalence of the graph tensor to
   `diag_{2^g} tensor M_2^{tensor k}` uses the tripartite stabilizer
   normal-form classification (Bravyi-Fattal-Gottesman); exact local maps for
   the N=9 frames were verified via counts/cuts rather than explicit 64x64
   local Cliffords.
5. **No general-tensor price**: tripod/Euclidean prices are evaluated on
   stabilizer normal forms; no price is assigned to arbitrary nonlinear
   tensors from wire pictures.
