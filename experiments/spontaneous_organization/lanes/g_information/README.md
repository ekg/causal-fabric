# Lane G — Information, tensor geometry and representation (team 1)

Read `DIRECTION.md` first. Governing program brief:
`SPONTANEOUS_ORGANIZATION_PROGRAM.md`; orientation record:
`notes/spontaneous_organization/orientation.md`.
Primary memo: `notes/spontaneous_organization/programs/G_information_team1.md`.

## Question

Which algebraic / information-theoretic / matroidal / tensor-geometric
invariants of a finite realized organization survive changes of representation
and coarse-graining, and which are artifacts of the declared local frame or
residual partition? In particular, revisit the inherited projection loss,
correlation/state-count premium, causal realization, and resource geometry, and
connect them to the seven-level program (especially snapshot blindness to
legality/reachability/robustness).

## Artifacts

- `g_core.py` — exact finite relational core: r-wise closures `J_r`,
  projection loss `L_r = |J_r(E)|-|E|`, exact box-cover/Boolean rank, local
  relabelings, surjective local quotients, marginalization, conditioning,
  coordinate duplication, residual union, matroid exchange test, plus exact
  log2-prime symbolic Shannon entropy, uniform-support total correlation,
  exact weighted full-box TC examples (product zero-TC and non-product
  positive-TC), and the exact support-box/marginal-KL decomposition.
- `run_all.py` — deterministic computation of `data/results.json` and
  `visualizations/lane_g_map.svg`; reads the committed Round-32/34 certificates
  and the committed Stage-1 path6 schedule results read-only (hashes recorded).
- `verifier.py` — independent recomputation of key checks + 29 tamper probes.
- `test_g_info.py` — 15 tests.
- `data/results.json` — schema v2 exact certificates (ints/Fractions in
  log2-prime linear form; `decimal_12dp` fields are display approximations).
- `data/sources.json` — external literature ledger with URLs, theorem/page
  labels and retrieval status.
- `visualizations/lane_g_map.svg` — accessible summary diagram.

## Exact results (highlights)

1. **Coarse-graining calculus (proved; exhaustively verified).** `L_1` is
   non-increasing under coordinate-wise surjective local alphabet quotients,
   marginalization, and conditioning; every `L_r` is non-increasing under
   conditioning; all `L_r` are invariant under local bijections and residual
   relabeling. For `r>=2`, quotient and marginalization monotonicity FAIL:
   explicit 3-tuple triangle counterexamples give `L_2: 0 -> 1`; exhaustive
   3x2x2 checks give 240/4096 `L_2` quotient violations and 0 `L_1` violations.
   Coordinate duplication never decreases `L_1` (exact identity
   `L_1(dup_i E)=|pi_i(E)|*|box(E)|-|E|`; 675 strict increases, 0 decreases on
   binary ternary relations); residual merging can increase (28) or decrease
   (96) total loss over all ordered pairs of 2x2 relations.
2. **Static premium trivialization (proved).** Without masks or transitions,
   unrestricted and lossless minima for `R` residuals both equal
   `min{n1+n2 : n1*n2 >= R}`; static state-count premium is 0. With masks, the
   Round-32 spec's static snapshot has 5 distinct `(output,mask)` classes and
   SSR minimum total 5 (`(2,3)` witness independently checked with 0 errors),
   while operational minimum is 6 and lossless minimum 9 (replicated 14).
3. **Loss vs Shannon TC (corrected exact identity/bound).** For a nonempty
   uniform-on-support law `p(t)=1/|E|`, `H(p)=log2|E|`, coordinate marginals
   `p_i(x)=n_i(x)/|E|` are fiber-weighted, and
   `TC(E)=sum_i H(p_i)-log2|E| = log2(|box(E)|/|E|) - sum_i D_KL(p_i || Uniform(pi_i(E)))`
   `= D_KL(p || prod_i p_i) >= 0`. Hence
   `TC(E) <= log2(|box(E)|/|E|)=log2(1+L_1/|E|)`, with equality iff every
   coordinate marginal is uniform on its projection (coordinate-balanced),
   not for every uniform-on-relation law. For the uniform-on-support law, the
   zero equivalence `TC=0 iff E=box(E) iff L_1=0` is exact. The L-shape
   `{(0,0),(0,1),(1,0)}` has `L_1=1`,
   `TC=log2(3)-4/3=0.251629167388...` bits while
   `log2(|box|/|E|)=log2(4/3)=2-log2(3)=0.415037499279...` bits; the difference
   is `2log2(3)-10/3<0` (certified by `3^6=729<1024=2^10`). Balanced families
   attain equality: even parity `E_k` has `L_1=2^(k-1)` and TC=1 bit for all
   `k>=2`; diagonal `m` has `L_1=m^2-m` and TC=log2 m. For arbitrary
   distributions on a full box (`L_1=0`), the general criterion is
   `TC=D_KL(p || prod_i p_i)=0` iff the distribution factorizes as the product
   of its coordinate marginals (independent coordinates), not merely because
   the support is a full box: the nonuniform product law
   `[[1/3,1/3],[1/6,1/6]]` (marginals `(2/3,1/3)` and `(1/2,1/2)`) has
   `L_1=0` and exactly `TC=0`, whereas the non-product full-box law
   `[[2/5,1/10],[1/10,2/5]]` has `L_1=0` and `TC=13/5-log2(5)>0`; any law
   whose support is not a full box has `TC>0`.
4. **Boolean rank vs loss spectrum.** `L_1=0` iff nonempty relation is a single
   box (Boolean rank 1). Exhaustive census on 2x2 (16) and 2x3 (64) relations;
   on 2^3, equal `(L_1,L_2,depth)=(4,0,2)` occurs with Boolean rank 2 and 3,
   while Boolean rank 2 occurs with `L_1=1..6`.
5. **Resource geometry of the certified premium.** Over the 91 budgets
   `b1+b2<=14`, unrestricted feasibility is the principal up-set
   `b1,b2>=3` (Pareto minimum `(3,3)`), lossless feasibility is the non-convex
   L-shaped up-set `(b1>=6,b2>=3) or (b1>=3,b2>=6)` (Pareto minima `(6,3),(3,6)`),
   premium 3 peak / 3 total states. Minimal operational fiber loss is 1, so the
   premium is not determined by loss magnitude.
6. **Support families are not matroids.** The committed Round-32 component-0
   support family `{0,3,4},{2,5},{1,5,6}` fails matroid exchange (40 violations
   among subsets; e.g. `I={2,5}, J={0,3,4}`) and is non-uniform.
7. **Stage-1 schedule evidence (corrected count).** Committed Stage-1 exact
   enumeration: path6 has 10/80 enabled disruption-free length-5 goal-reaching
   schedules; at length 6 there are 160 enabled disruption-free histories, all
   160 terminal without disruption, with 35/160 goal-reaching and 125 failing
   (only 5 all-scaffold dead ends as a subset; 32 endpoints, 7 goal endpoints).
   Terminality is not goal failure; the values and source hashes are recorded
   in `data/results.json` (`stage1_scheduling_evidence`) and checked by
   `verifier.py`.

## Commands

```
python3 -m experiments.spontaneous_organization.lanes.g_information.run_all
python3 -m experiments.spontaneous_organization.lanes.g_information.verifier
python3 -m pytest experiments/spontaneous_organization/lanes/g_information/test_g_info.py -q
```

## Nonclaims

- All statements are finite exact relational facts; no physical, quantum,
  gravitational, evolutionary-selection, priority or complexity-hardness claim.
- The Round-32/34 numbers are reused read-only from committed certificates and
  independently re-audited here; no historical file is modified.
- No claim that entropy or matroid relaxations are exact for operational
  realization; the evidence points the other way.
