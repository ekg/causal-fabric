# Round 27 Independent Audit Record

Candidate audited: `d6f7940f55c8d202ed53796c5cf077c9a95323f7`.
Auditor: fresh read-only reviewer agent (no repository edits). The reviewer
environment lacked a shell tool, so it performed a static line-by-line audit
and independent hand recomputation of all load-bearing values from
`experiments/round26_round27/core.py` and `data/results.json`; the supervisor
re-ran the executable gates afterward.

## Substantive verdict

**PASS, no P0/P1 blockers.** The reviewer independently recomputed and matched:
11/11 check groups; 6 explicit + 12 generated synthesis/prediction cases;
query/held-out word counts; partial mismatch word `(1,1)` length 2 and traces;
resource certificate counts; linear F2/F3 Hankel ranks and quotient sizes;
GF(2)/rational rank gap 2 vs 3 and nonlinear power-of-two obstruction;
composition 1 vs 4; alphabet 3 vs 1; shift/cumulative recoding relation values;
async network 12 downsets/12 linear extensions/12 predictor classes vs 4
physical states; echo/precharged uniqueness counterexample; Lean declaration
count 56 and theorem-map name match; 12 source records with fields and quote
hash presence; absence of forbidden Lean tokens; non-vacuity of the 3→2 Moore
example; and conservative claim wording.

## Verification limitation closed by supervisor

The reviewer could not execute shell commands. The supervisor ran and
confirmed on the audited revision:

* `python3 tools/check_round26_all.py` → `PASS`
* `python3 tools/check_round26_lean.py` → `PASS` (4 modules, 36 theorems)
* `python3 tools/check_round26_round27.py --json` → `overall: PASS`
  (`lane_checks=11`, `lane_claims=12`, `lean_theorems=56`,
  `lean_statement_checks=6`, `source_records=12`, `root_claim_rows=5655`)
* `python3 -m pytest -q round26_tests/test_round27_contract.py` → passed
* `REPRO_JOBS=16 bash tools/reproduce.sh --quick` → passed on the baseline
  candidate (`4802 passed across 427 files`, Lean build, theorem probe, claims
  and manifest checks), and is re-run as the final gate after these audit
  documentation/precision fixes.

## P2 findings and resolutions applied before final commit

* **P2-1 H6 uncommitted artifact.** Added
  `notes/round26_round27_adversarial.md` summarizing the independent
  adversarial worker's H1–H6 report; H1–H5 are recomputed as lane checks and
  H6 is explicitly marked as bounded follow-up design information, not
  promoted to a claim or stored result.
* **P2-2 `redundant4` wording.** Corrected comments/report/manuscript:
  the 4-state lab machine has an **unreachable fourth state** (reachable
  4→3 quotient); the genuine behavioural duplicate-state collapse is the Lean
  3-state-to-2-class example.
* **P2-3 docs verification.** Added `docs_sha256` to
  `experiments/round26_round27/manifest.json` and made
  `tools/check_round26_round27.py` verify every manuscript/note/source/test
  doc hash, not merely existence.
* **P2-4 recoding table precision.** Expanded `recoding_equivalence` to a
  computed seven-row R1–R7 table: explicit `pi_s(x)=s xor x` bijections,
  4-state zero-delay causal recoder and causal inverse verified on all
  initial states and words length ≤4 (`words_checked=1364`), R5 zero extra
  machine states/zero delay with charged 16-entry input-label table, R6
  computed adjacency `J4`/row sum 4/state-alphabet/zero-clock profile, and R7
  labeled behavior plus zero-input context checks (shift resynchronizes,
  cumulative zero input is identity).
* **P2-5 async protocol wording.** Claims, result note and manuscript now state
  the declared convention that firing a disabled event is a self-loop
  (availability query) and that a partial-transition legitimate-schedule-only
  or coarser observation protocol may collapse historical classes.
* **P2-6 unformalised generalizations.** Explicitly disclosed in claim
  caveats: Lean proves the residual quotient and cardinality bound; uniqueness
  up to initial-state-preserving isomorphism rests on the classical theorem
  and exact 2-state enumeration; upward closure is exercised at N→N+1.
* **P2-7 hygiene.** Removed dead `if False` branches and scratch comments;
  updated STATUS to reflect completed audit and final gate.
* **P2-8 provenance.** Web-search/fetch response IDs and per-source caveats
  remain in `source_validation.json`; quote hash is checked by the lane
  checker; no claim of exhaustive literature search is made.

## Final disposition

All substantive audit items pass and every P2 precision/documentation finding
has been addressed. The commit is suitable for push/approval once the final
quick contract and lane checker on the final tree pass and `HEAD == origin/main`.
No scientific blocker remains; open research directions (distributed
saturation beyond product profiles, general nonlinear classification,
representation-independent geometry, categorical unification, and external
specialist review) remain explicitly scoped as future work.
