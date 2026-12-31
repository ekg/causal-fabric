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
  coordinate duplication, residual union, matroid exchange test.
- `run_all.py` — deterministic computation of `data/results.json` and
  `visualizations/lane_g_map.svg`; reads the committed Round-32/34 certificates
  read-only.
- `verifier.py` — independent recomputation of key checks + 14 tamper probes.
- `test_g_info.py` — 11 tests.
- `data/results.json` — exact certificates (ints/Fractions only).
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
3. **Loss vs Shannon TC (proved finite).** For uniform-on-relation
   distributions, `TC(S_i | Q=q) = log2(|box(E_q)|/|E_q|) = log2(1+L_1/|E_q|)`,
   so `L_1=0` iff conditional TC = 0. Magnitudes separate: even parity `E_k`
   has `L_1=2^(k-1)` but TC = 1 bit for all `k>=2`; diagonal `m` has
   `L_1=m^2-m` and TC = log2 m. Zero support loss does not imply statistical
   independence for nonuniform weights (exact 2x2 counterexample).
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
