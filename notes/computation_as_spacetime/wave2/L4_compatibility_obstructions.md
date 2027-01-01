# L4 — Local-to-global compatibility obstructions (Wave 2)

*Research-worker note, 2027-01-02. Timeboxed pass (strict 25-minute limit); no commit.*

## 1. Orientation (per `DIRECTION.md` / `COMPUTATION_AS_SPACETIME_PROGRAM.md`)

- **Question.** Given local computational relationships (factors, local sections, local
  marginal supports), when is there a globally compatible section/fabric, and what
  exactly fails when there is not? This is the program's §C (tensor/constraint
  compatibility, sheaves/gluing) and §H (inverse: which global structures realize local
  data) in miniature.
- **Alternatives tested.** (i) Pairwise/marginal consistency is enough to guarantee a
  global section (true only under acyclicity/join-tree structure); (ii) global section
  existence and marginal reconstructibility are the same question (they are not: an
  empty global join is a *satisfiability* obstruction, a non-box fiber is a
  *join/4NF* obstruction with nonempty global sections); (iii) a contextuality
  (empty-global-section) reading of every obstruction (false for the Round-32 corner,
  where three global sections exist).
- **Progress / boundary / failure.** Progress = exact, reproducible finite separation of
  two obstruction types with positive acyclic control and exact invariants (rank,
  separator, closure, star/corner). Boundary = results are finite, factorization- and
  scope-relative, computed for declared factorizations; no physical/curvature/quantum
  claim. Failure would be treating an empty global relation's trivial `J_r` profile as a
  reconstruction result, or equating the Round-32 corner with strong contextuality.
- **Anti-metric guard.** The deliverable is not a count of witnesses; it names exact
  mechanisms (frustrated XOR cycle; 4-critical clique vs 3 values; alpha-acyclic join
  tree; non-box corner) and where each boundary lies.

## 2. Exact experiment (all numbers from `results.json`)

Location: `experiments/computation_as_spacetime/wave2/L4_compatibility/`
- `experiment.py` — self-contained exact computation (stdlib only), writes `results.json`.
- `independent_check.py` — independent from-scratch recomputation (does not import the
  experiment), loads `results.json` and the certified Round-32 projection certificate;
  65/65 checks pass.
- `results.json` — full exact tables.

Reproduce from repo root:

```
python3 experiments/computation_as_spacetime/wave2/L4_compatibility/experiment.py
python3 experiments/computation_as_spacetime/wave2/L4_compatibility/independent_check.py
```

### 2.1 Parity triangle — pairwise consistent, no global Boolean section

Variables `x,y,z ∈ {0,1}`; constraints `x⊕y=0`, `y⊕z=0`, `x⊕z=1` (all binary).

- Each factor has 2 tuples; every pair of constraints is jointly satisfiable
  (`2` solutions each over the 3 variables); all three jointly: **0**. All pairwise
  factor projections on overlaps agree (each singleton marginal `{0,1}`).
- Global section count: **0**. Strong 2-consistency (arc consistency) holds; strong
  3-consistency (path consistency) fails: `(x,y)=(0,0)` satisfies `x⊕y=0` but has no `z`
  satisfying both other factors.
- GF(2) system: coefficient rank **2**, augmented rank **3**, inconsistent; one cycle,
  XOR of RHS around cycle = 1 (required 0); in `±1` gauge edge signs `(+1,+1,-1)`
  multiply to **-1** against the cycle identity `+1`. The constraint hypergraph is
  non-Helly (three pairwise-intersecting edges `xy,yz,xz` with empty total
  intersection), not alpha-acyclic; primal graph `K3`, treewidth 2, cycle rank 1,
  vertex connectivity 2.
- Probabilistic version with pair marginals uniform on `{00,11}`, `{00,11}`, `{01,10}`:
  single marginals agree (uniform), so it is a no-signalling pairwise family. The
  exact rational linear system for a joint distribution is *signed*-consistent (rank
  7, free dimension 1: particular `(1/2,0,-1/2,1/2,0,0,1/2,0)` plus `t` times
  `(-1,1,1,-1,1,-1,-1,1)`), but nonnegativity forces `t ≥ 1/2` and `t ≤ 0`, so **no
  joint distribution exists**. This is the sharp distinction: no-signalling guarantees
  a signed (negative-probability) realization, not a nonnegative one.
- Note: because the global relation `E = ∅`, its own `J_r(E)` profile is trivially
  `∅` at every level; the level-1 over-approximation here is in the *local factor
  supports* (box `{0,1}³` of size 8 vs 0 sections), and the level-2 factor projection
  relaxation is already empty. Local pair factor ranks: matrix rank 2, Boolean rank 2.

### 2.2 K4 3-coloring — local-to-global failure not caught by path consistency

Four variables domain `{0,1,2}`, constraints `v_i ≠ v_j` on all 6 edges.

- Global sections: **0** (χ=`4`, ω=`4`, α=`1`). Every one-edge-deleted `K4-e` has
  **6** colorings, and every proper induced subgraph is 3-colorable (`K1`: 3,
  `K2`: 6, `K3`: 6). K4 is 4-critical/vertex-critical.
- Pairwise factor consistency holds on all overlaps (all edges project to all
  distinct pairs). Strong 2-consistency and strong 3-consistency (path consistency)
  hold; strong 4-consistency fails: any consistent triple uses all 3 colors and has no
  extension to the fourth vertex. So the obstruction is detected only at global
  arity 4, unlike the parity triangle (detected at arity 3).
- Hypergraph `K4` edges: not alpha-acyclic, primal cycle rank 3, treewidth 3, vertex
  connectivity 3, Helly violation false (some edges disjoint). Local edge constraint:
  matrix rank 3, Boolean rank 3; K3-facet relation: all flattening ranks 3, Boolean
  rank 6 (only singleton boxes in the support).

### 2.3 Acyclic join-tree positive control

Variables `A,B,C,D,E` domain `{0,1,2}`; cliques `Q1=ABC` (all distinct),
`Q2=BCD` (`b≠c, c≠d`), `Q3=CDE` (`c≠d, d≠e`); join tree `Q1—Q2—Q3` with separators
`{B,C}` and `{C,D}` (size 2 each); running-intersection property verified for every
variable (`A:{0}`, `B:{0,1}`, `C:{0,1,2}`, `D:{1,2}`, `E:{2}`).

- Pairwise factor projections on overlaps agree; global sections: **24**; exact
  join-tree DP count: **24**; every one of the 6 + 12 + 12 local clique tuples extends
  to a global section (min extension counts 4, 2, 2 respectively). All assertions of
  the positive control hold.
- Global relation `E` (24 tuples): `J_1(E)=243`, `J_2(E)=J_3(E)=J_4(E)=J_5(E)=24`;
  decomposable level 2. Flattening ranks: `3` for every `1|4` split; `6` or `9` for
  `2|3` splits. Boolean rank not computed (`|E|=24` exceeds the exact box-cover
  budget 12). Hypergraph alpha-acyclic (GYO reduction empties), primal cycle rank 2,
  treewidth 2, vertex connectivity 1 (C is a cut vertex).
- Caveat: the generic scope-relative strong-k diagnostic fails at k=3 because ternary
  scopes make some pair assignments vacuously consistent (e.g. `A=B=0` cannot extend
  to `C`); this is not a join-tree obstruction. The load-bearing positive-control
  statement is Beeri et al. Theorem 3.4(7): pairwise-consistent database over an
  acyclic scheme is globally consistent.

### 2.4 Round-32 corner witness (certified data; cross-checked)

Fibers `E_q` for 7 charts, 2 components, local state sets `{0,1,2}` (from
`experiments/round26_round32/round33/data/projection_certificate.json`; embedded copy
matches the certificate field-for-field):

`q: (0,0),(2,0),(1,0),(0,1),(0,2),(1,1),(1,2),(2,1),(2,2)` distributed over
`q=0..6`, with `E_5 = {(1,1),(1,2),(2,1)}` and `E_6 = {(2,2)}`.

- Chartwise boxes: only `q=5` is non-box. `E_5` size 3; box closure size 4; missing
  corner `(2,2)`; loss 1; `J_1` size 4 (not decomposable), `J_2` size 3 (exact).
  Minimal star size for `(2,2)` = **2**, with witness matching coordinates
  `(2,1)` for coord 0 and `(1,2)` for coord 1 (matches certificate
  `minimal_star_size=2`, `corner_witness`, `q5_levels`).
- Across all charts the realized union is all 9 local pairs, each exactly once
  (functional `rho`; every pair has a global chart section). But chartwise box
  closures have **10** placements vs 9 realized: `(2,2)` appears in the box closures
  of both charts 5 and 6. Reconstructing chartwise from component marginals is
  therefore ambiguous/non-functional.
- Support intersections: exactly **1** over-approximated pair: `(2,2)` has component
  supports intersecting in `{5,6}` while its realized chart set is `{6}` (excess 1);
  all other 8 pairs have intersection = realized chart. This is the exact
  `order_ok=false, factorization_ok=false` defect from the Round-32/33 corpus, read as
  guarantee-vs-realization failure of marginal chart recovery.
- `E_5` matrix flattening rank **2**, Boolean rank **2** (cover by a row box plus a
  cell box or column box plus a cell); empty separator between the two declared
  components, so the corner is a pure correlation not carried by any shared coordinate.
  This is a join-dependency/4NF obstruction (Fagin), **not** strong contextuality:
  global sections exist (three in `E_5`, nine across charts).

### 2.5 Parity fiber tensor (finite tensor/marginal witness)

Even-parity support `E = {x⊕y⊕z=0}` on `{0,1}³` (4 tuples).

- Marginal closure: `|J_1|=8`, `|J_2|=8`, `|J_3|=4`; loss 4 at levels 1 and 2;
  decomposable only at level 3 (matches the Round-33 parity family for `k=3`).
- All 3 flattening ranks = **2**; real tensor rank exactly **2**, certified by the
  explicit decomposition `T = ½(u⊗u⊗u + v⊗v⊗v)` with `u=(1,1)`, `v=(1,-1)` (values
  verified exactly over Q). Boolean rank **4** = support size: every combinatorial box
  inside the support is a singleton. Contrast: real/algebraic rank 2 vs Boolean rank 4
  vs marginal closure loss 4 — three inequivalent diagnostics.

## 3. Primary literature checked (what was read vs. lead only)

1. **C. Beeri, R. Fagin, D. Maier, M. Yannakakis, "On the Desirability of Acyclic
   Database Schemes," J. ACM 30(3):479–513, July 1983.** PDF read:
   https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-jacm83a.pdf
   (also https://cse.unl.edu/~choueiry/Documents/jacm83a.pdf). Condition 3.7 (p. 485)
   defines pairwise/global consistency and notes the converse fails in general; the
   cyclic `AB,BC,AC` pairwise-consistent but not globally-consistent example is
   Figure 4, p. 486 (the same 3-cycle structure as our parity triangle). Condition 3.9
   (join tree) p. 486; Condition 3.10 (running intersection) p. 487; Theorem 3.4
   pp. 488–489: acyclicity is equivalent to (7) "Every pairwise consistent database
   over R is globally consistent" and (9) "R has a join tree". Used for the positive
   control and the pairwise-consistency criterion; no novelty claimed.
2. **R. Fagin, "Multivalued Dependencies and a New Normal Form for Relational
   Databases," ACM TODS 2(3):262–278, Sept. 1977.** PDF read:
   https://www.comp.nus.edu.sg/~lingtw/papers/fagin.pdf. Theorem 1 (p. 266): `X↠Y`
   holds iff `R` is the join of its projections; Proposition 3 (p. 271): tuple-exchange
   condition (the `(1,2),(2,1) ∈ R` and `(1,1) ∈ R` ⇒ `(2,2) ∈ R` corner rule); 4NF
   Theorem 3 (p. 268). Used to identify `E_5` as the fixed-chart 2-component
   join/4NF/MVD violation (not strong contextuality).
3. **S. Abramsky, A. Brandenburger, "The Sheaf-Theoretic Structure of Non-Locality
   and Contextuality," New J. Phys. 13 (2011) 113036; arXiv:1102.0264v7 (33 pp.).**
   PDF read (v7): §2.4–2.5 measurement cover and empirical model / no-signalling
   (pp. 6–7); Proposition 3.1 (p. 10) global section ⇒ deterministic non-contextual
   hidden variable; §6 defines `S_e = {s : ∀C, s|C ∈ supp(e_C)}` and strong
   contextuality `S_e=∅` (p. 18); Proposition 6.3 (p. 20) strong contextuality ⇔
   maximal contextuality; Proposition 6.4 (p. 20) ⇔ support CSP has no solution;
   Theorem 8.1 (pp. 23–24) factorizable hidden-variable realization ⇔ global section;
   Theorem 5.9 no-signalling ⇔ negative-probability realization. Used for the
   empty-global-section/contextuality vocabulary and the signed-vs-nonnegative
   distinction in the parity probabilistic check.
4. **Lead only (not read in this pass).** A. N. Vorob'ev, "Consistent Families of
   Measures and Their Extensions," Theory Probab. Appl. 7(2):147–163, 1962,
   DOI 10.1137/1107014 — located by search as the classical marginal-extension
   counterexample source; primary text not fetched. Our parity triangle is
   independently covered by Beeri et al. Figure 4 and by exact computation here.
   T. G. Kolda, B. W. Bader, "Tensor Decompositions and Applications," SIAM Review
   51(3):455–500, 2009, DOI 10.1137/07070111X — search-level background for the
   flattening-rank/CP-rank relation; not theorem-verified here. Our rank claims are
   self-verified (exact flattenings + explicit CP decomposition), not imported.
5. **Elementary, no literature claim.** K4 3-coloring as strongly 3-consistent but
   not 4-consistent; K4 4-critical; all verified exhaustively in this experiment.
   No priority/novelty claim is made for any finite example.

## 4. Findings and limits

- Two inequivalent local-to-global failures for finite causal fabrics:
  **(I) satisfiability obstruction** — local sections pairwise consistent (parity
  triangle) or strongly 3-consistent (K4 3-coloring), global join empty;
  **(II) join/4NF obstruction** — global sections exist, but chartwise marginal
  reconstruction over-closes (`E_5` → missing corner `(2,2)`, support intersection
  `{5,6}` vs realized `{6}`). The Round-32 witness is of type II; the parity triangle's
  probabilistic version is a strong-contextuality/type-I support obstruction.
- Acyclicity (join tree) is the exact structural boundary for type I in relational
  databases (Beeri et al. Thm 3.4(7)); the join-tree control confirms the guarantee
  constructively (pairwise consistency → 24 global sections; DP = brute force).
- Rank/closure invariants separate from satisfiability: parity fiber has real tensor
  rank 2 but Boolean rank 4 and marginal closure order 3; `E_5` has rank 2/Boolean
  rank 2 and closure order 2.
- **Limits / residual risks.** All objects finite and small; conclusions are relative
  to declared factorizations, scopes and domains. `J_r(E)` on an empty global relation
  is trivial; the level-1 over-approximation used for parity/K4 is computed from the
  declared local factors, not from `E`. Exact Boolean rank is capped at `|E| ≤ 12`
  (join-tree relation not covered). The strong-k consistency diagnostic is
  scope-relative for ternary constraints (see §2.3 caveat). No physical, causal-geometry
  or quantum claim; no novelty claim beyond the exact self-contained computations and
  their literature cross-checks.
- **Unresolved.** Whether a factorization-independent invariant refines the join loss
  (wave-1 C4 open question); whether the type-II lossless premium is unbounded for an
  infinite family; whether the type-I/type-II distinction aligns with sheaf
  cohomology vs. 4NF obstructions beyond these finite witnesses.
