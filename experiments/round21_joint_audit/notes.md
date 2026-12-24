# Round-21 lane `round21_joint_audit` — independent audit of joint encoding

Lane: `round21_joint_audit` (prefix `R21JA-`), baseline `d5e9a35`.  This lane
reads `experiments/round21_joint_encoding/data/results.json`, its manifest and
`claims.tsv` as **data only** and does not import the target package.  It
reimplements the finite checks independently with Python `int`/`Fraction`.

Audited claims and independent results:

1. **Integrity/schema:** target results SHA-256 and source hashes match; ten
   target claims are schema-valid; target summary has all checks passed.
2. **GF(2^t) directions:** independently verifies fields `GF(2^t)` for
   `t=1..8` by exponentiation and checks all `q+1` projective-direction
   partitions pairwise meet-discrete for `t=1..4` (3,5,9,17 directions);
   independently confirms every compatible partition pair in the 15-state
   four-state lattice satisfies `q_u q_v>=4`.
3. **Base atlas and cliques:** independently enumerates the 15 partition RGS,
   all unlabeled graphs `n<=4`, and all assignments with/without constants;
   recomputes products and ceiling sums; recomputes exact clique costs
   `m=2..8` by compatibility-graph clique search.  All 36 base rows and all
   clique rows match the target; K4 has the unique positive n<=4 one-shot
   log gap (1 bit).
4. **Regularized/weighted atlas:** independently enumerates all 52 unlabeled
   graphs `n<=5`, computes optimal half-integral covers and threshold
   `T(chi)`, constructs actual projective-direction partitions at `T` and
   `T+1`, and verifies exact product/ceiling equalities; recomputes all 218
   integer-weight rows (`{1,2}` weights on `n<=4`) and the rational-weight
   witnesses; independently enumerates all vertex-cover polytope vertices for
   `n<=4` and confirms every vertex is half-integral.
5. **Analytic boundaries and constants-forbidden stars:** independently checks
   clique threshold arithmetic and the star construction (`center classes
   2^{2t-1}`, leaf classes `2`, exact cost `2t+k-1`) for `k<=4,t<=3`.
6. **Verdict:** zero discrepancies against target exact recomputation; all
   checked target claims are supported.  Target open problems (general
   constants-forbidden `C_t`, below-threshold non-clique exact values,
   restricted-gate survival systems, non-prime-power designs) remain open.

Reproduce:

```
python3 -m experiments.round21_joint_audit.run_all
python3 -m pytest -q tests/test_round21_joint_audit.py
```
