# Coordinator post-audit ledger — Round-22 remediation

- Historical goal snapshot: `5aab9aa` (auditor-disapproved); historical lanes,
  manuscripts and audit rows preserved unchanged.
- Remediation project: `proofs/lean_mathlib` (Lean `v4.37.1`; Mathlib4 rev
  `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf`). 9 modules + umbrella, 15 public
  theorem probes, checker `tools/check_necessary_organization_mathlib_lean.py`
  9/9 PASS; invoked automatically by `tools/check_necessary_organization_lean.py` (run by `tools/reproduce.sh --quick`), without changing the historical `tools/reproduce.sh` hash or adding test-file counts.
- New claims: `proofs/lean_mathlib/necessary_organization_mathlib/claims.tsv`
  MM-00..MM-05 with matching theorem_map and notes.  The historical root
  `claims.tsv` (5,612 rows) and Round-17–19 provenance manifests are preserved
  verbatim to keep historical hashes/snapshots valid.
- D-R22-04 pre-remediation audit row preserved in
  `experiments/round22_adversarial_audit`; resolution recorded in
  `report_round22_post_audit.md` and the Mathlib metadata.
- Discharged: projective families all-`t`; half-integral extreme points and
  rounding; unconditional weighted joint law/clique threshold; Vandermonde MDS
  and general hypergraph collapse; complete DAG-partition equivalence;
  multi-boundary interface tables; general constants-forbidden construction,
  lower bound, ceiling accounting and uniform threshold.
- Residual open scope: exact nonmultiple/prime-power hypergraph optima;
  rational-weight/below-uniform-threshold exact constants-forbidden costs;
  arbitrary capacities/non-projective `m>2^t+1` realization; topology
  optimization; all earlier Round 1–21 open frontiers.
