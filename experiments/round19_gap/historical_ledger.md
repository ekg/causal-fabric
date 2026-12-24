# Historical refuted ledger for `round19_gap`

At reference snapshot `64cb316`, Round-19 claims R19GAP-07/08/09/10/11 asserted `G*` minimum product
`2916 = 4·3^6` (the original text also contained an arithmetic typo `2·3^6=1458`) (profile `(3,3,3,3,3,3,4)`), `R4* = 1458`, `Delta = 1 bit`, and `Delta(tG*)=t` bits
unbounded under the coordinate-wise product.  The exact original rows remain in `claims.tsv` with
status `refuted` and are preserved here verbatim in summary:

- R19GAP-08 (historical): `|X|=4, m=7`; claimed realizable minimum `2916`, profile `(3,3,3,3,3,3,4)`;
  R4* `1458`; `Delta=1` bit; claimed all 16 profiles <=1458 infeasible.
- R19GAP-07 (historical): table rows `(4,5)=144`, `(4,6)=648`, `(4,7)=2916`, `(5,7)=6480`,
  `(5,8)=34560`, `(5,11)=5242880`, `(6,7)=9720` and 12 positive-gap rows.
- R19GAP-09/11 (historical): claimed `Delta(tG*)=t` bits unbounded and a constant product gap
  density `1/(2+6 log2 3)`, with `2916^t` realizable versus `1458^t` component-wise local bound.

**Refutation.** The solver's strict partition-index ordering plus irreflexive adjacency forbade
repeated discrete partitions even though `meet(id,id)=id`.  Under message semantics the valid
witness `0011,0101,0110,0123,0123,0123,0123` has pairwise discrete meets and product
`2^3·4^4=2048`; exhaustive enumeration with replacement over all partitions (including constants)
gives minimum `2048`, profile `(2,2,2,4,4,4,4)`.  The exact integer collision bound
`sum_i a(q_i)<=C(4,2)=6` with `a(1,2,3,4)=(6,2,1,0)` yields `(prod q_i)^2>=2^22`, closing the
log-product gap (`R4*=1458`, `log2(2048/1458)=log2(1024/729)`).  The distinct-partitions-only
variant still has optimum `2916` and additive `t`-bit gap against R4* alone, but is explicitly
labeled as a non-model variant.  Corrected claims are R19GAP-13..16.  The 3-edge structural
counterexample (Section 5) is unaffected and remains preserved.
