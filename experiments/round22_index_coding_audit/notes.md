# Round-22 index-coding/C5 independent audit

This lane independently reimplements the C5 scalar and vector codes, MAIS
computation, Shannon entropy mask-combination verification, and block bounds
without importing `experiments/round22_index_coding`.

Checks:
- target manifest/source hashes, 7 checks, 8 claims and exact schema;
- scalar binary 3-bit code exhaustive over all 32 input states and 8 broadcast
  classes, with all five neighbor-based demands recovered;
- t=2 rank-5 vector-linear code exhaustive over all 1024 inputs, 32 broadcast
  values with fiber 32, explicit decoder masks and all demands recovered;
- MAIS = alpha(C5) = 2 with five maximum independent sets;
- independent symbolic mask algebra: sum of seven submodularity pairs and five
  decoding equalities gives coefficient 2 on H(Y) and -5 on t, verifying the
  exact Shannon lower-bound certificate;
- block lower/upper bounds for t=1..8, strict gap t/2 over MAIS and exact t=2
  match;
- claim ledger: seven proved, one conjectural/open-scope.

No discrepancy found. No non-Shannon separation, general persistent-gap
classification, priority, or completed-theory claim is made.
