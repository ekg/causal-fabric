# Status — active goal mxyg3lem-z1tb6w

**Updated:** Round-8 selected frontier certificate integrated, independently replicated, and verified; goal evaluator reports the goal satisfied (`experiments.round8_goal.evaluator`).
**Prior goal:** `mxyekpyt-hmqc3n` (Round 7/7B) complete and independently audited at commit `6e4800e`.

## Selected frontier result

**Target (a) — arbitrary-SLP additive/affine CA prediction (matching reduction/conditional lower bound):**

- fixed binary radius-one GF(2) **Rules 60, 90, 102** (plus affine complements 195, 165, 153);
- arbitrary noncanonical binary-concatenation SLP of `g` distinct reachable nodes and length `N`, binary `T` and binary `i`, single-cell output;
- boundaries: dyadic ring, infinite zero-padded line, open absorbing block with interior backward cone;
- **Theorem `R8-A3-OPHARD-60-90-102`** (certificate `R8-A-RULE60-90-102-OPHARD`): polynomial-time many-one reduction from parity-CNF/circuit parity to a single Rule-60/90/102 query with `g, log N, log T, log i = poly(m)`; no deterministic `poly(g, log N, log T)` algorithm unless **`P = parity-P`**.
- A1 independently proves the zero-padded-line Rule-102 case (`experiments/round8_additive_theory/notes.md`, Theorem 3); A3 proves ring/line/open interior and Rules 60/90/102.
- **Adversarial replication:** A5 (`ea868e4`) + X1 (`000cf3c`) independently reproduced the repaired reductions; two trivial-edge implementation defects were found and fixed (`AB-19`, `A1-C10`).
- **Source novelty:** S1 (`sources/round8_findings.md`) records **partially novel** (`R8-C46`): Frobenius/automaticity/SLP-query ingredients prior, exact compressed-row parity reduction new by targeted search-based absence.
- **Open:** Rule 150/105 remain undecided; no unconditional lower bound; canonical-dyadic SLPs remain polynomial; Rule-110 H1 remains conjectural. Targets B and C are not claimed resolved as universal theorems.

## Verification checkpoint

- Full integrated quick suite verified: **1173 tests passed**, **29 Lean jobs** including new `Round8` target, and all manifests verified (16 Round-8 manifests, 84 Round-8 hashes; total prior manifests unchanged).
- `claims.tsv`: **1462** integrated claims (19 Round-8 lane ledgers plus S1 source ledger; canonical five statuses).
- Reproduce contract: `bash tools/reproduce.sh --quick` (seed, full pytest, Lean build, manifest verification); certificate checks via `tests/test_round8_frontier_certificate.py` and `experiments.round8_goal.certificates`.
- Report: `report_round8.md`; selected certificate: `experiments/round8_additive_bounds/proof_certificate.json`.
- Worktree/main checkpoint committed and pushed to `origin/main`; `git status` clean after the final checkpoint commit.

## Other Round-8 outcomes retained

- A2 restricted algorithms; A4 boundary distinctions; B3 block-CA q-ary encoding/no-go (conditional/unfixed fixed-rule claim not enough for target B); B1/B2/B4 H1 remains conjectural; C1 scoped profile-relative theory with C4 qualifiers; C2 finite models; C3 Lean core (62 theorems); X1 matrix (50 rows: 12 pass, 4 conditional, 4 model-dependent, 28 refute, 2 unverified); X2 goal evaluator; X3 benchmark; X4 bridge; X5 certificate registry/checker.
