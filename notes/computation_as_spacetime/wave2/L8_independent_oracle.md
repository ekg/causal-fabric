# L8 — Independent Oracle for Finite Causal Configuration Families

*Wave-2 independent verifier lane. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md` and `notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md` in full. Stdlib only; no commit; no files outside this lane, its test, and this note.*

## Orientation

- **Question addressed.** Can an independently implemented, deliberately non-enumerative oracle certify the finite Wave-2 laboratory objects — configuration families, forcing order, ternary conflict, linear extensions, parity/coloring obstructions, covering views and finite-state eventual periodicity — so later lab artifacts can be cross-checked against exact definitions and numbers?
- **Alternative formulations / assumptions.** A configuration family is the rooted set system `(E,C)` of van Glabbeek–Plotkin Definition 1.1 + 1.15 (`empty in C`), NOT assumed hereditary. Heredity is measured separately because causal downsets of a poset are rooted but not downward closed under arbitrary event removal; equating the two would destroy the forcing recovery of a causal order. No global clock, foliation, metric, graph topology or physical interpretation is assumed.
- **Advance / boundary / failure.** Advance: paired independent algorithms plus direct theorem checks, all exact and deterministic. Boundary: finite scope only (`n <= 5` for Dedekind counts, `n <= 8` for grids/CA rings); equal views at depth 6 are finite certificates, not an all-depth proof (though connected regular graphs of equal degree share the infinite universal cover analytically). Failure would be any disagreement between paired algorithms or theorem checks; none occurred (11/11 checks pass).
- **Avoiding proxy progress.** No counts are treated as conceptual progress. The lane's value is a reusable exact oracle and a primary-source correction: Wave-1 `CANDIDATE_FOUNDATIONS_WAVE1.md` cites `vGP Ex. 19` for ternary conflict, but the primary PDF labels ternary conflict **Example 1** (p.3) and Example 19 (p.36) is a different non-hereditary family.
- **Unresolved.** Infinite/locally finite configuration structures, unbounded-state generativity, resource-bounded geometry forcing and quantum/indefinite-order fabrics are outside this finite oracle.

## Definitions implemented

- **Configuration family.** `E = {0,...,n-1}`; subsets as integer bitmasks; `C` sorted list of masks with `0` in `C`. Rootedness and heredity reported.
- **Forcing order.** `e <= f` iff every configuration containing `f` also contains `e`. Computed by nested loops and by bitset containment of configuration-index sets; quotient equivalence classes and induced partial order computed.
- **Configuration-local order.** `d <_C e` iff every `C' in C` with `C' subset C` and `e in C'` also contains `d`.
- **Conflict.** `e # f` iff no configuration contains both; pairwise compatibility is absence of conflict.
- **Linear extension.** Total order extending the strict poset; enumerated by minimal-element backtracking and counted by subset DP.
- **XOR cycle.** `x_i XOR x_{i+1} = b_i` over GF(2), indices mod `n`; exhaustive assignments vs Gaussian elimination.
- **Coloring obstruction.** Proper colorings by brute force vs chromatic polynomial by deletion–contraction (Read 1968, Theorem 1).
- **Rooted covering view.** Canonical string of the depth-`k` unfolding along non-backtracking walks; sibling subtrees sorted. SHA-256 of UTF-8 stored for depths 0..6; exact strings for depths 0..3.
- **Finite-state dynamics.** Bit `i` = cell `i`, ring boundary mod `n`, ECA neighborhood `nb = 4*left + 2*center + right`, output `(rule >> nb) & 1`. Floyd cycle finding vs orbit dictionary vs full functional-graph decomposition.

## Exact findings (see `results.json`)

- **Config families.** Rooted hereditary counts for `n=0..5`: `1, 2, 5, 19, 167, 7580` = Dedekind `2,3,6,20,168,7581` minus one; antichain backtracking and direct bitset enumeration agree for `n<=4`. All rooted families on 3 events: 128, of which 109 have all events active; 19 hereditary; active-all counts `1,1,5,109,32297` for `n=0..4` by bitset and formula.
- **Forcing.** Over all 128 rooted families on 3 events, nested-loop and bitset agree, forcing is always a preorder with partial-order quotient, every configuration is a lower set, and the quotient is the unique lower-set poset extension (128/128). Quotient-size distribution: 1 event: 2 families, 2 events: 18, 3 events: 108. On poset-downset families (chain, diamond, two-2-chain, grid 2x3), forcing quotient equals the original poset.
- **Ternary conflict witness.** `C = P({d,e,f}) \ {{d,e,f}}`: rooted hereditary, all pairs compatible, triple absent, forcing discrete identity, conflict empty. Exhaustive search over all 19 labeled posets on 3 events × 8 symmetric irreflexive conflict relations (152 pairs; 98 conflict-hereditary) finds **0** prime-event-structure models. Analytic obstruction recorded.
- **Disjunctive causation.** `C = {empty,{0},{1},{0,2},{1,2}}`: global forcing discrete, while config-local order has `0 <_C 2` in `{0,2}` and `1 <_C 2` in `{1,2}`.
- **Linear extensions.** Antichain4=24, chain4=1, diamond4=2, fence4=5, two-plus-two4=6, grid 2x2=2, grid 2x3=5, grid 2x4=14. Backtracking = DP; `x<=y` iff `x` precedes `y` in every extension, checked on all 19 labeled posets on 3 events (count distribution 1:6, 2:6, 3:6, 6:1). Grid DP counts match hook-length formula and Catalan numbers `1,2,5,14`.
- **Parity / coloring.** XOR cycles `n=3..6` over all `b`: brute force = Gaussian; solvable iff even parity; solvable counts `4,8,16,32`; solution count 2; ranks `n-1`, inconsistent augmented rank `n`. `b=111, n=3` unsat witness: brute 0, rank 2, augmented rank 3. For `b=0`, every coordinate determines every other (2 sections). K3, K4, C5 chromatic polynomials (low→high): `[0,2,-3,1]`, `[0,-6,11,-6,1]`, `[0,4,-10,10,-5,1]`, matching brute counts `q=0..5`. K4: 0 proper 3-colorings, 24 proper 4-colorings, chromatic number 4; every 3-vertex subset is K3 with 6 proper 3-colorings.
- **Covering views.** Depth-0..6 rooted views group as `{C3,C4,C5,C6}` and `{K4,K33}`; C3 vs C6 and K4 vs K33 have identical views at all roots/depths tested despite differing n, edge count, bipartiteness, girth and diameter. `C6 -> C3`, `i -> i mod 3`, is a verified 2-fold graph covering (fibers size 2). No finite covering between K4 (4 vertices) and K33 (6 vertices) by vertex-order divisibility; both connected 3-regular, hence share the infinite 3-regular universal cover.
- **Eventual periodicity (Rule 90, Rule 110).** Exact `(mu, lambda)`: rule90 n5 seed1 `(1,3)`, n6 `(1,2)`, n7 `(1,7)`; rule110 n5 seed1 `(5,1)`, n6 seed1 `(2,9)`, n5 all-ones `(1,1)`; rotation-left5 `(0,5)`; zero-fill shift5 `(5,1)`. Floyd = orbit dictionary = functional-graph decomposition for every state of all 8 systems; `mu+lambda <= |S|` and cycle states distinct checked.

## Primary sources and qualifications

- **van Glabbeek, R. J. and Plotkin, G. D. (2009).** “Configuration structures, event structures and Petri nets.” *Theoretical Computer Science* **410**(41), 4111–4159. DOI `10.1016/j.tcs.2009.06.014`; arXiv:0912.4023. Primary PDF read: https://homepages.inf.ed.ac.uk/gdp/publications/config_Mogens.pdf (accessed 2027-01-01). Checked: Definition 1.1 p.2; Definition 1.3 and Example 1 (ternary conflict, `E={d,e,f}`, every proper subset enabled, full set not) p.3; Definition 1.6 and Theorem 2 (`L(E(C))=C`) pp.3–4; Definition 1.15 rooted p.6; Example 19 (`E={a,b,c}`, `C={empty,{a},{b},{a,b},{a,c},{b,c}}`) p.36. **Correction:** Example 19 is not the ternary-conflict family; it is non-hereditary (missing `{c}`), pairwise-complete and omits the triple. This is recorded as `SC-01` in `results.json`.
- **OEIS Foundation Inc., A000372** (Dedekind numbers), https://oeis.org/A000372 (accessed 2027-01-01). Values `2,3,6,20,168,7581` for `n=0..5` read; comment notes count includes empty antichain and `{{}}`. Used only as cross-check of computed `Dedekind(n)-1`.
- **Read, R. C. (1968).** “An Introduction to Chromatic Polynomials.” *Journal of Combinatorial Theory* **4**, 52–71. PDF read: https://math.berkeley.edu/~mrklug/ReadChromatic.pdf (accessed 2027-01-01). Checked: chromatic polynomial definition and complete-graph formula pp.54–55; Theorem 1 deletion–contraction pp.55–56; Theorem 6 cycle formula p.62.
- **Angluin, D. (1980).** “Local and global properties in networks of processors (Extended Abstract).” STOC 1980, pp.82–93, DOI `10.1145/800141.804655`. **Metadata only** (Utah STOC bibliography/DBLP/DOI); full text not obtained in timebox. C3/C6 and K4/K33 view facts are proved directly by the oracle, not attributed to a full-text theorem reading.
- **Internal prior.** `notes/computation_as_spacetime/wave1/CANDIDATE_FOUNDATIONS_WAVE1.md` T1/T4/T5/T7 and `WAVE2_BRIEF.md`; the vGP Example 19 attribution there is corrected above.

## Reproduce and validate

```
python3 -m experiments.computation_as_spacetime.wave2.L8_independent_oracle.run_all
python3 -m pytest -q tests/test_l8_independent_oracle.py
```

`results.json` is deterministic (sorted keys, indent 2, trailing newline, no floats); the test rebuilds it byte-for-byte and verifies every theorem check, exact value set, stdlib-only import hygiene, and source qualification.

## What this does not claim

The oracle does not prove novelty of the underlying mathematics (configuration structures, Dedekind numbers, deletion–contraction, universal covers, finite-state periodicity are established). It certifies exact finite instances and paired-algorithm agreement for later cross-checking. Views at depths 0..6 are finite certificates; the regularity argument supplies the all-depth equality for the declared graphs. No physical, quantum-gravity, curvature, agency or emergent-geometry claim is made.
