# Round-19 R19CAUD independent core audit (`round19_core_audit`)

Owner: `round19-core-audit`, prefix `R19CAUD-`, round 19. This lane owns only
`experiments/round19_core_audit/**` and `tests/test_round19_core_audit.py`.
Root documents (`ROUND19_BRIEF.md`, `claims.tsv`) and the audited lanes
(`round19_foundation`, `round19_distinctions`, `round19_gap`,
`round19_algebra`, `round19_prior_art`) are read **strictly as committed text /
JSON / TSV** and never imported, executed as evidence, or edited. All
arithmetic is exact (`int`, `fractions.Fraction`, GF(2)); no floats, RNG,
clock, third-party libraries or sibling imports occur in owned modules or
tests. Every scan is bounded by the declared caps; analytic statements are
proved or inspected symbolically and never inferred from finite checks.

## 1. Commands and reproduction

```bash
python3 -m experiments.round19_core_audit.run_all
python3 -m pytest -q tests/test_round19_core_audit.py
python3 tools/verify_manifests.py
```

`run_all` executes 9 self-contained core checks and 5 static/metadata checks,
writes canonical sorted `data/results.json` and `manifest.json` with SHA-256 and
byte counts, and fails if any check fails. Rebuild is byte-identical on the
committed snapshot.

## 2. Manifest, hash, schema and status audit (R19CAUD-09)

All five audited lane manifests were verified against the committed snapshot:
`data/results.json` SHA-256 and every `source_sha256` entry match (0 mismatches),
required schema fields (`lane`, `owner`, `prefix`, `round`, `results_file`,
`results_sha256`, `source_sha256`) are present and consistent, and the
coordinator tool `tools/verify_manifests.py` reports 64 verified Round-19 hash
entries including all five lanes. Claim headers (9 canonical columns), ids,
prefixes, owners, rounds, unique ids and evidence fields conform for all 62
audited local claims; integrated `claims.tsv` ids and canonical statuses agree
with the local ledgers. Canonical status collision recorded as D-03: the
coordinator map sends local `qualified` to integrated `independently
reproduced` for R19AUD-10/11/12/14/15.

## 3. Self-contained local theorem checks (R19CAUD-02)

Own partition-lattice enumeration (`|X| = 2,3,4`, Bell numbers 2/5/15):
single-input pairs 4/25/225 with predicted compatible 3/12/60; joint two-input
triples 8/125/3375 with predicted compatible 7/94/2188; empty-input compatible
outputs exactly 1 per `n` (only the 1-class universal partition), and binary
map counts 2 under empty meet = top versus 4 under bottom. 0 mismatches against
the truth-table factorization test; matches R19FND-02/07 evidence rows exactly.

## 4. Global realization and exact solver audit (R19CAUD-03)

Own exact bounded solver over normalized edge partitions reproduces:
broadcast `n=3` cap2 infeasible (0/4 assignments), cap3 feasible (1/5) min 3
classes; two_source `n=4` caps `(2,2,4)` feasible 6 assignments min 8 classes;
diamond `n=3` injective feasible min 10 classes; chain2 `n=3` injective
feasible min 6 classes; fanout-separated cap `(2,2)` feasible. Own capacity-free
meet propagation agrees with solver feasibility on two_source, diamond and the
constant-boundary infeasible case. Organization-gap instance recomputed
`C_realizable = 3`, `C_local = 2` (Delta 1 class). Status label caveat D-02:
R19FND-08's `independently reproduced` is an in-lane certificate per its own
strongest objection.

## 5. Capacity and cost conventions vs Revision 2 (R19CAUD-04)

Exact integer ceiling `ceil(log2 k) = (k-1).bit_length()` verified for `k=1..32`;
3,5,6,7 classes are non-powers with fractional `log2`. Free fanout shares the
source message and cap (broadcast cap2 infeasible while two separate cap2
edges feasible); boundary decoders uncharged (cost 3 not 6). Capacity
monotonicity cap2 -> cap3 holds. Capacitated feasible sets are not
intersection-closed: two 2-class partitions on `n=3` meet to the 3-class
discrete partition violating cap2. Decoupled tail/head witness on `n=2` cap2 is
feasible (1 tail, 1 head) while global is infeasible (0). Sign convention:
charging a shared edge twice gives `Delta = 2 - 4 = -2` classes (invalid),
proper single charge gives `Delta = 0`.

## 6. Distinctions audit (R19CAUD-05)

All 15 partitions of a 4-point set over four declared experiment families:
sufficient counts 15/4/1/2 equal `prod Bell(block sizes)`; unique coarsest
sufficient target; every sufficient message factors target = phi o m; wrong
direction factorization refuted (identity does not factor through a coarser
target). Restricted allowed operations `{[0,1,2,2],[0,0,1,2]}`: both sufficient,
incomparable, join = target `[0,0,1,1]` not allowed, no coarsest allowed
sufficient message. Shared-edge gap: joint 4 classes vs decoupled 2; class gap
2, bit gap 1; cap scan 1..4 gives 0/0/0/1 realizations. EQ_2 exact protocol DP
gives depth 3; fooling set 4 and GF(2) rank 4 give only 2 bits; rectangle
partition 8 gives 3 bits, so rank/fooling bounds are not tight. Local-view cap4
gives 0 realizations although each local view is constant. Naive ledger 9
refuted + 1 open (N9), 7 open problems preserved.

## 7. Organization-gap audit (R19CAUD-06/07)

Own exact enumeration and exact rational LP vertex enumeration reproduce:
chains `L=1,2,3` min products 4/16/64 and R1 = R1+DMB bits 2/4/6; tree `n=4`
two-leaf min product 16, R1 = 3 bits (insufficient), R1+DMB = 4 bits; diamond
min product 16, R1 = 4 bits, DMB vacuous; independent-bit tree family analytic
`2^{2k}` vs R1 `2^{k+1}` (gap `k-1` bits, `k=2..5`; `k=2` exact). Minimal
structural counterexample `(theta, theta, identity)` with `theta =
{0,1,2}|{3}`: own enumeration finds 1039 feasible tuples, 0 with product <= 4,
min product 8 (assignment `(trivial, theta, identity)`), R1 = R1+DMB = 2 bits,
Delta = 1 bit. **Corrected G* audit (baseline repair):** exhaustive multiset
search over all 15 partitions (`C(21,7)=116280` multisets, repetition and
constants allowed) gives unique optimal pairwise-orthogonal product **2048**,
profile `(2,2,2,4,4,4,4)` (three balanced binary splits plus four discrete
partitions). The historical distinct-only subset search (`C(15,7)=6435`) gives
`2916`, profile `(3,3,3,3,3,3,4)`, preserved only as a labeled variant. R4*
integer profile search with `q in [2,4]` (and also `[1,4]`) gives unique minimum
`1458`, profile `(2,3,3,3,3,3,3)`, equality `sum 1/q_i = 5/2`; R4*-only
diagnostic log-gap is `log2(1024/729)`. Exact collision minima
`a(1..4)=(6,2,1,0)`, disjointness `sum a<=6`, and `q^2*2^a>=16` give
`(prod q)^2>=2^22=4194304`, hence `R4c=2048`, `combined=2048`, and
`Delta_combined(G*)=0`; all 22 declared rows have combined gap 0. Product
additivity verified by own enumeration (single gadget min 2, product min 4,
21316 feasible assignments); corrected product rows have gap 0 while historical
distinct-only rows give ratios 2,4,8. Naive joint AM-GM fraction equals
`800704476782743824084831595134976/297558232675799463481 > 4194304`.
Old claims R19GAP-07/08/09/11 (2916/1-bit/unbounded) are refuted for the
standard model and preserved in the historical ledger; no unbounded gap is
claimed for the corrected pairwise family.

### Relaxation validity notes (qualified)

* R1, R1+DMB, R4/R4* and the declared gap nonnegativity are confirmed valid.
* D-05: `relax_decoupled_lp` R2 imposes `b_{v,e} >= sum_{i in In(v)} b_{v,i}`,
  the reverse of kernel containment (`b_out <= sum b_in`). R2 remains a valid
  lower bound because free incidence shadows can be set to 0 internally, and
  two-layer `R2 = R1` is unaffected, but the docstring's "cardinality form of
  the exact partition constraint" is inaccurate.
* D-06: `vertexwise_bound` R5 internal local minima all vanish (`b=0` feasible),
  so R5 reduces to output terms over max incidence degree. Valid but weaker
  than the description; documented as a discrepancy.

## 8. Algebra audit (R19CAUD-08)

All 320 GF(2) pairs (16 matrices `M` x 4 row maps + 16 matrices `L`) agree on
the five linear factorization conditions; all 176 factor-exists pairs have an
explicit verified `A` with `A M = L`. Scalar-rank witness `[1,0]` vs `[0,1]`
has equal rank 1 without rowspace containment. AND on `F2^2` has period
subspace dim 0 (min linear rank 2) vs XOR dim 1 (rank 1); 3-class partition is
not linearly realizable over F2 on the same X. 8-point witness joint counts
reproduce `c({1,2}) c({1,3}) = 4*5 = 20 < 21 = 7*3 = c({1,2,3}) c({1})` under
the declared 0-based mask convention, and Ingleton absolute counts
`4*3*6*6*6 = 2592 > 2500 = 5*5*5*4*5`; `U_{2,4}` has 0 pairwise-independent
quadruples over F2 (all 81 scanned) and explicit pairwise-independent vectors
`(1,0),(0,1),(1,1),(1,2)` over F3/Q.

## 9. Prior-art Revision 2 compliance (R19CAUD-10)

`ROUND19_BRIEF.md` contains all required Revision 2 normative clauses: naming
`finite deterministic acyclic message network` and time-unrolling semantics,
empty meet = top, `ceil(log2 |image|)` bit costs, cost-preserving relaxation
map with nonnegative Delta, classical anchor ledger (Armstrong 1974,
Witsenhausen 1976, Appuswamy et al. 2011, Ahlswede et al. 2000, Yang 2017,
Zhang-Yeung 1998, Koulgi et al. 2003, Fong 2015, Ashby 1958 and others),
Tier 1/2/3 scope tiers, first-theorem map T1-T7, and no completed unification
or priority claim. Audited claims/notes contain no affirmative overclaim; every
occurrence of "unification" is negated or remediation context. Historical
R19AUD findings, ten required revisions, the coordinator remediation record and
honest negatives are preserved verbatim in the prior-art lane. Minor
discrepancy D-07: audited lane claims do not explicitly tag Tier 1/2/3.

## 10. Historical findings preserved

The prior-art audit-time findings are preserved without modification:
(1) local kernel condition is classical quotient factorization / functional
dependency / one-way footprint; (2) global problem is monotone `Pi(X)`-CSP =
deterministic network function computation; (3) organization gap is a familiar
relaxation gap that can be unbounded; (4) partition structure matters (`Pi_3 =
M_3`, `Pi_4` contains `N_5`, scalar bounds loose); (5) hidden BRIEF assumptions
(empty meet, relaxation accounting, fractional log2, fanout, topology, boundary,
local gates, cycles, named cost); (6) automata/behavioral/categorical/
cybernetics/tensor/CSP overlaps are analogies or require extra declarations.
Honest negatives preserved: no novelty claim for the foundational construction
or gap existence, no completed unification/priority, no asymptotic promotion
from finite caps, no quantum/SR/physics/biological/P-vs-NP claim, and historical
Rounds 1-18 results/open problems remain intact.

## 11. Verdict ledger summary

43 audited claims/central claims: confirmed 31, qualified 9, open 3, refuted 0
(exact counts in `data/results.json.summary.verdict_counts`; the ledger marks
R19FND-09, R19GAP-07, R19GAP-10 and R19DIST-13/R19ALG-09 frontier rows
qualified/open where this timebox did not re-enumerate every declared row or
where an open problem is preserved).

## 12. Discrepancy register and residual risks

Nine severity-tagged entries D-01..D-09 are recorded in
`data/results.json.discrepancy_register`, each with affected claims, description,
concrete coordinator remediation and status:
* D-01 moderate naming `spacetime network` without time semantics (Revision 2
  clause 1);
* D-02 moderate status `independently reproduced` for in-lane certificates
  (R19FND-08, R19GAP-06);
* D-03 minor canonical status collapse of `qualified` -> `independently
  reproduced` (R19AUD-10/11/12/14/15);
* D-04 minor stale R19AUD-15 evidence wording after Revision 2;
* D-05 minor R2 reversed internal inequality;
* D-06 minor R5 internal zero-minimum degeneracy;
* D-07 minor missing Tier 1/2/3 labels in lane claims;
* D-08 minor mixed cost conventions requiring a manuscript crosswalk;
* D-09 informational secondary prior-art records requiring primary re-fetch.

Residual risks: this is an in-lane independent reimplementation, not a
third-party replication; timeboxed audit did not re-run all 7425 foundation
solver calls, all gap pairwise table rows, or all algebra F2^4 spread/CA/tensor
checks; D-01..D-09 remain coordinator/lane remediation tasks; snapshot manifest
hashes depend on the read-only committed files at this worktree state.
