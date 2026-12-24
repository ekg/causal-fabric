# Round-22 independent adversarial audit

Independent attackers inspect all 14 Round-22 target lanes as committed JSON/TSV/text (never
importing sibling lane code), recompute key exact witnesses and check hygiene: no floats in
results, no RNG/clock/third-party/sibling imports, manifest/source/results hashes, claim schema,
statuses, and root-claims integration.

Adversarial tests cover: constants-forbidden V1-empty threshold edge case, K4 t=1, odd
prime-power p=3 star 20 vs18; hypergraph finite rounding/fixed alphabet/nonmultiple-open;
C5 code/entropy/MAIS; distributed-XOR, Vámos Ingleton and Zhang–Yeung witnesses; tree path AC
and layout conflict; solver primal/dual witnesses recomputed independently from stored
coordinates; source caveats/no positive priority claims; static Lean semantics (unconditional
declarations have no certificate hypotheses, no forbidden tokens, theorem_map/claims coverage).

Discrepancy/refutation ledger (preserved in `results.json` and `claims.tsv`):
- D-R22-01 resolved: initial affine threshold lacked V1-empty exception (K3 t=1); corrected and
  re-audited (K3 required_t=1).
- D-R22-02 refuted-preserved: threshold-free R21 law (K4 t1, R21JE-11).
- D-R22-03 refuted-preserved: naive odd prime-power same-formula law (p3 star 20 vs18, R22CF-08).
- D-R22-04 open-qualified: general R21 weighted Lean theorem remains certificate-scope
  (HalfIntegralCover/DualCertificate/ProjectiveFamily hypotheses); new unconditional star,
  hypergraph single-edge, persistent modular-sum, operational local-table and shared-interface
  theorems were added but do not discharge that general LP/projective gap.
- D-R22-05..08 source/scope qualifications retained (ZY garbled PDF math, Vámos/Ingleton blocked
  originals, Bar-Yossef/Reed-Solomon blocked fulltext, open CA depth between bounds).

No priority, completed-classification, or physics/agency claim is made.
