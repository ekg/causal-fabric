# Round-22 hypergraph collapse independent audit

This lane reimplements exact rational LP vertex enumeration, GF(2^s) Vandermonde
MDS rank/accounting, and exhaustive finite partition searches without importing
`experiments/round22_hypergraph`.

Checked:
- target manifest/source hashes, 8 checks, 9 claims and exact schema;
- five rational LP covers: 3/2 triangle pairs, 1 path P3, 4/3 complete 3-uniform
  K4^(3), 5/2 weighted triangle, 1 single 3-edge;
- ten MDS constructions (five hypergraphs, scales 1 and 2): R, M, s, t, class counts,
  all R-subset rank checks (zero bad subsets) and exact weighted cost match target;
- exhaustive partition searches on 2 and 4 states for triangle pairs and path P3,
  matching target product/ceiling values including triangle t=1 rounding 2 vs 1.5;
- independent block/remainder arithmetic for the triangle block t0=4 and bounded
  fixed-alphabet impossibility instances;
- claim ledger: 8 proved, 1 conjectural, explicit open scope.

No discrepancy found. The audit does not replace the analytic theorem in the target
notes and makes no priority or completed-theory claim.
