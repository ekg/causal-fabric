# Lane X5 — Round 8: independent proof/certificate registry and verifier

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`. This lane builds a machine-readable certificate
registry and an independent bounded verifier for tracks A/B/C. It does not
produce new mathematical theorems; it checks whether claimed proof,
counterexample and algorithm certificates are pinned, executable and linked to
adversarial and novelty audits.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round8_certcheck.run_all
python3 -m pytest -q tests/test_round8_certcheck.py
# verify the committed registry without rewriting results (bounded pytest):
python3 -m experiments.round8_certcheck.verifier \
  --registry experiments/round8_certcheck/registry.json
```

Artifacts:

- `experiments/round8_certcheck/core.py` — standard-library helpers: SHA-256,
  claim-ledger loading, path confinement, Lean declaration-span extraction,
  sorry/admit detection, markdown-section extraction and test-node parsing.
- `experiments/round8_certcheck/candidates.py` — source specs for 10 existing
  Round-7 candidates on tracks A/B/C.
- `experiments/round8_certcheck/builder.py` — deterministic registry builder
  that pins artifact hashes, claim statement hashes, Lean theorem statement
  hashes, test file hashes and audit excerpts.
- `experiments/round8_certcheck/verifier.py` — bounded verifier and pytest
  runner.
- `experiments/round8_certcheck/registry.json` — committed machine-readable
  certificate registry.
- `experiments/round8_certcheck/results.json` — per-certificate verification
  report and summary.
- `experiments/round8_certcheck/manifest.json` — SHA-256 manifest for registry,
  results, source, claims, notes and test file.
- `experiments/round8_certcheck/claims.tsv` — claim ledger.
- `tests/test_round8_certcheck.py` — unit, negative-control and end-to-end tests.

## 1. Certificate schema

Each registry certificate is a JSON object with:

- `certificate_id`, `target` (`A`/`B`/`C`), `kind`
  (`proof`/`counterexample`/`algorithm`), `status`, `title`, `model_scope`,
  non-empty `assumptions`;
- `claim_refs`: non-empty list of theorem-statement IDs, each with
  `{ledger, ledger_sha256, id, statement_sha256, status}`; the primary claim's
  status must equal the certificate `status`;
- `theorem_ids`: optional Lean `theorem`/`lemma` declarations, each with
  `{name, file, declaration_kind, statement_sha256}`; the declaration span is
  extracted from the exact proof file up to its top-level `:=` and hashed;
- `proof_files`, `implementation_files`, `data_files`: exact
  `{path, sha256}` refs;
- `counterexample` (`kind == "counterexample"` only): machine-readable
  `{refuted_claim_id, summary, instance, claimed_outcome, observed_outcome}`
  with a non-empty witness object and distinct claimed/observed outcomes;
- `test_invocations`: non-empty list of bounded pytest nodes
  `{node, test_file_sha256, expected: "pass"}`;
- `adversarial_audit`: an accepted verdict plus a hashed adversarial claim
  reference and hashed audit artifact;
- `novelty_audit`: an accepted verdict plus a hashed source-audit claim
  reference, hashed findings artifact, section label and exact excerpt that
  must occur inside that section.

## 2. Verification rules and rejection conditions

The verifier rejects a certificate when any of the following holds:

- **metadata-only**: no verified proof/implementation/data artifact, a proof
  certificate with no proof file, an algorithm certificate with no
  Python/Lean implementation containing a callable, a counterexample with no
  valid witness, or no executable `test_invocations`;
- **hash or path failure**: missing/empty/oversized artifact, path escaping the
  repository root, malformed digest, or SHA-256 mismatch for any artifact,
  ledger, test file or audit artifact;
- **claim/theorem failure**: missing ledger or claim ID, unknown label,
  statement hash mismatch, status mismatch, missing Lean declaration,
  declaration-kind mismatch, or theorem statement hash mismatch;
- **failed test**: pytest returns non-zero, test function is missing from the
  pinned test file, invalid expectation, or timeout/total-budget exhaustion;
- **audit-linkage failure**: missing or unaccepted adversarial verdict,
  missing/mismatched adversarial claim, missing or unaccepted novelty verdict,
  missing novelty section, or excerpt absent from that section;
- **budget/registry failure**: per-certificate artifact/claim/theorem/test caps
  exceeded, total test cap exceeded, duplicate certificate IDs, wrong schema or
  non-accepted certificate counts.

Bounded policy (default): max 64 certificates; 24 artifacts per certificate;
8 MiB per file; 8 claim refs and 16 theorem IDs per certificate; 4 test
invocations per certificate; 24 test invocations per registry; 90 s per test;
240 s total test time. The verifier performs no unbounded search and only runs
declared pytest node IDs with `PYTHONDONTWRITEBYTECODE=1`.

## 3. Registered Round-7 candidates

Ten existing Round-7 candidates are registered: 3 for track A, 4 for track B
and 3 for track C; 2 proof, 6 counterexample and 2 algorithm certificates.

| Certificate | Target | Kind | Status | Primary claim | Adversarial audit |
|---|---|---|---|---|---|
| `X5-A-ALG-DYADIC-SLP` | A | algorithm | proved | `L7-L5-C4` | `L9R7-C31` independently reproduced |
| `X5-A-CEX-OPEN-BOUNDARY-TRUNCATION` | A | counterexample | refuted | `L9R7-C16` | `L9R7-C16` refutation confirmed |
| `X5-A-CEX-FROBENIUS-SUPPORT` | A | counterexample | refuted | `L9R7-C19` | `L9R7-C19` refutation confirmed |
| `X5-B-THM-CONDITIONAL-LIFT` | B | proof | proved | `R7H-08` | `L9R7-C29` independently reproduced |
| `X5-B-CEX-PERMUTIVE-NOT-BIJECTIVE` | B | counterexample | refuted | `L9R7-C23` | `L9R7-C23` refutation confirmed |
| `X5-B-CEX-RING-NILPOTENCE` | B | counterexample | refuted | `L9R7-C25` | `L9R7-C25` refutation confirmed |
| `X5-B-ALG-SHIFT-RELATION` | B | algorithm | proved | `L7-L6-C4` | `L9R7-C31` independently reproduced |
| `X5-C-THM-COLLAPSE-RECOVERY` | C | proof | proved | `L1R7-C5` | `L9R7-C2` independently reproduced |
| `X5-C-CEX-CLOCK-CONVENTION` | C | counterexample | refuted | `L9R7-C4` | `L9R7-C4` refutation confirmed |
| `X5-C-CEX-QUIESCENCE` | C | counterexample | refuted | `L9R7-C6` | `L9R7-C6` refutation confirmed |

`X5-B-THM-CONDITIONAL-LIFT` pins only the proved conditional implication
(`R7H-08`): its assumptions explicitly keep H1 for Rule 110 unverified
(`R7H-09`, `L9R7-C29`). `X5-C-THM-COLLAPSE-RECOVERY` also pins 10 Lean theorem
declarations in `proofs/lean/Round7.lean` by exact statement-span hashes.

## 4. Committed verification result

`python3 -m experiments.round8_certcheck.run_all` reports:

- accepted 10/10 certificates (0 rejected), 0 registry errors;
- accepted by target: A=3, B=4, C=3;
- accepted by kind: proof=2, counterexample=6, algorithm=2;
- 82 file/ledger checks, 40 claim references, 10 Lean theorem declarations,
  15 bounded pytest invocations, 15 passed;
- manifest validation `passed`.

The negative-control tests verify rejection of metadata-only certificates,
failed tests under a real pytest subprocess, hash tampering, missing files,
claim/status mismatches, theorem statement/sorry failures, missing or
ungrounded adversarial/novelty links, duplicate IDs, test timeouts and budget
excesses.

## 5. Scope, limitations and open risks

- Acceptance certifies **package integrity and test outcomes**, not the truth
  of the linked mathematical statements beyond the claims/audits/test checks
  they cite.
- At the Round-8 base commit no Round-8 lane outputs exist in this worktree;
  the committed registry verifies existing Round-7 candidates and is the
  intake gate for Round-8 certificates once their lanes produce hashed
  artifacts, test nodes, adversarial verdicts and novelty-audit links.
- Only candidates with an explicit adversarial claim row in
  `experiments/round7_adversarial/claims.tsv` and a source-audit linkage are
  registered; Round-7B claims and future Round-8 candidates without those
  links are intentionally not accepted by this gateway until they are audited
  and added to the registry.
- Counterexample and proof checks are bounded to declared artifacts and pytest
  node IDs; they do not replace independent mathematical proof checking or a
  Lean rebuild (the Lean declarations are hash/statement/sorry checked, while
  `tests/test_round7_lean.py` owns the full `lake build`).
- The registry pins lane-local claim ledgers rather than the integrated root
  `claims.tsv`, so later integration edits to the root ledger do not alter
  certificate statement hashes; lane-ledger changes require rebuilding the
  registry.
- A registry acceptance is only as strong as the tests it invokes; a vacuous
  test could pass. Certificates therefore also require concrete proof or
  implementation artifacts and machine-readable witness/audit fields.
