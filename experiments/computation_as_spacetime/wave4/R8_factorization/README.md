# R8 — Factorization invariants, join loss, support intersections, and the lossless premium

Wave-4 exact experiment (Computation as Spacetime). Stdlib only; no external dependencies.

## Files

- `experiment.py` — computes all tables and writes `results.json`.
- `independent_check.py` — from-scratch verifier (does not import `experiment.py`); prints `{"ok": true, "checks": 300, ...}` and exits 0 iff all checks pass.
- `results.json` — generated exact output.
- `tests/test_r8_factorization.py` — pytest suite.

## Run (from repo root)

```bash
python3 experiments/computation_as_spacetime/wave4/R8_factorization/experiment.py
python3 experiments/computation_as_spacetime/wave4/R8_factorization/independent_check.py
python3 -m pytest experiments/computation_as_spacetime/wave4/R8_factorization/tests -q
```

## What is computed

1. **Factorization invariants (parity theorem).** For even-parity relations
   `E_n = {x in {0,1}^n : sum x = 0 mod 2}`, n=2..8, all A in `{1,2,3,n}`:
   exact `min_pi ord(E_n^pi)`, exact box-cover number `beta(E_n^pi)`, and the
   formula `ord = ceil(n/A)`, `beta = 2^(ceil(n/A)-1)`. All partitions are
   enumerated for n <= 5; for n=6..8 every feasible block count m is checked
   via canonical partitions. Maximal-box checks confirm each parity-class box
   is inside E, disjoint, covering, and maximal. Unrestricted A=n collapses both
   invariants to 1. Single-corner `E_5`: loss 1 / ord 2 at A=1; loss 0 / ord 1
   at A=2 (one block).
2. **Join loss and support intersections.** Exhaustive check over all 350
   functional two-component charted realizations on 2x2 local states with
   1..3 charts: `sum_q |J_1(E_q)\E_q|` equals
   `sum_{unreachable}|X_s cap Y_t| + sum_{reachable}(|X_s cap Y_t|-1)` in all
   350; losslessness iff (L1) all intersections <=1 and (L2) every nonempty
   intersection is reachable in its unique chart in all 350. Reproduces the
   certified Round-32 corner from `projection_certificate.json`: total loss 1,
   `X_2 cap Y_2 = {5,6}` (L1 fails).
3. **Conflict order / prime multiplicity.** Literal configuration complexes:
   parity `E_3` has conflict order 3; `E_5` and `E_5 x {0,1}` have conflict
   order 2; all prime multiplicities are 1 for relation complexes. The
   disjunctive-cause control (2 enabled via conflicting 0 or 1) has p(2)=2,
   separating prime multiplicity from the join defect.
4. **Cohomology vs join defect.** On the two- and three-component discrete
   covers the Čech cover has no overlaps, hence `H^1=0` while join loss is 1
   (`E_5`) and 4 (parity `E_3`). Nerve `H^1` over GF(2) is 0 for component
   covers and a join-tree context cover, and 1 for the parity-triangle context
   cover `{01,12,02}`. Cohomology detects the contextuality/unsatisfiability
   geometry, not the join defect.
5. **Lossless premium.** Exhaustive small incidence support-splitting search
   (Q <= 3, <=2 original states per component): 3136 specs, 1258 positive
   premiums, max premium 2. Complete-availability family `Q_m=m` charts, `m`
   states per component: unrestricted min peak `m` (cyclic perfect matchings),
   total join loss `m^2(m-1)`, each support intersection has size `m`;
   lossless support-splitting min peak `m*ceil(sqrt(m))`, premium
   `m*(ceil(sqrt(m))-1) -> infinity`. Exact exhaustive verification for m<=3;
   grid construction + lower-bound proof for m=4..8. Sequence: 0,2,3,4,10,12,14,16.

## Scope and honesty

- The lossless-premium family is proved in the **incidence support-splitting
  class** (state splits partition supports, availability is preserved, chart
  fibers are boxes, reachability is the set of nonempty singleton
  intersections). It is a declared relaxation of the Round-34 **operational**
  all-shared mask/transition class. It does **not** settle whether the
  operational Round-34 premium is unbounded.
- Exit from R8: `note notes/computation_as_spacetime/wave4/R8_factorization_invariants.md`.
- No physical, geometric, dynamical, quantum-gravity or generativity claims are
  drawn from static compatibility data.

## Primary source anchors checked in this pass

- R. Fagin, *Multivalued Dependencies and a New Normal Form for Relational
  Databases*, ACM TODS 2(3):262–278, 1977. Thm 1 p. 266, Prop. 3 p. 271,
  4NF Thm 3 p. 268. PDF read:
  https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-tods77.pdf
- S. Abramsky, S. Mansfield, R. Soares Barbosa, *The Cohomology of Non-Locality
  and Contextuality*, EPTCS 95:1–14, 2012, DOI 10.4204/EPTCS.95.1; arXiv:1111.3620.
  Prop. 3.1 p. 3, Prop. 3.2 p. 4, Props. 4.1–4.2 p. 5, Prop. 4.3 p. 6,
  Hardy false positive p. 6, limitations §8 p. 12. PDF read:
  https://arxiv.org/pdf/1111.3620
- C. Beeri, R. Fagin, D. Maier, M. Yannakakis, *On the Desirability of Acyclic
  Database Schemes*, JACM 30(3):479–513, 1983, DOI 10.1145/2402.322389. Thm 3.4
  pp. 488–489; Condition 3.7 p. 485; Fig. 4 p. 486. PDF read:
  http://cse.unl.edu/~choueiry/Documents/Beeri-JACM-1983.pdf
