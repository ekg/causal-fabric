# Round 30 Audit

Baseline: clean approved Round-29 commit
`71970a56bcbf562932b95a81a8696ef1a38ad443`.

## Audit iterations and remediation summary

Independent read-only worker audits (Bruschi/source audit, final adversarial
audit, verifier trust-boundary audit, checker reproduction audit, claims and
docs consistency audits, Lean/nonvacuity audits, exploration workers) found
the following issues; all have been remediated in the candidate tree:

1. **Bruschi–Pighizzini–Sabadini metadata error.** Corrected to STACS 88, LNCS
   294, pp. 334–345, 1988, DOI `10.1007/BFb0035857`; the Springer online
   deposit date 2006 is documented as not the original year, and metadata-only/
   full-text-not-re-read caveats are explicit for all three new records.
   Novelty matrix expanded to 6 rows including Lean formalization.
2. **Duplicate-support evidence gap.** Added deterministic
   `experiments/round26_round30/duplicate_search.py` and a seventh lane check
   `duplicate_support_scope`: exhaustive quotient-dedup `k=2,A=2,raw R=2` all
   participant patterns and all 16 binary output patterns (6,012 unique
   quotient specs: 5,904 R=2 / 108 R=1; 63,296 profiles checked; 144 specs with
   duplicate local options; zero multiset-only profiles, counterexamples or
   layout caps), plus multiset-vs-distinct Pareto equality on calibration
   specs. Duplicate elimination without changing other budgets is proved by canonical view-set replacement (Theorem 4); same-budget congruent quotient also proved; canonical
   guard normal form and congruent duplicate quotient/elimination are proved in
   the manuscript.
3. **Profile-semantics ambiguity.** Manuscript/claims/verifier now explicitly
   state profiles count reachable local states (every local state has nonempty
   exact support; dead states are removable). Round-28's dead-state-permissive
   convention difference and convention-insensitive crosscheck grids are
   documented; the earlier claimed `exhaustive R≤3` wording was replaced by the
   exact declared search domain and independent exploratory records.
4. **Verifier trust boundary.** `verifier.py` now validates finite availability
   well-formedness including disabled stuttering, participant sets, profile
   arity/positivity, owner=min(participant); recomputes/compares all cover
   certificate fields and digests; verifies frontier down-set minimality plus
   cutoff/layer completeness; corruptions now cover 18 categories (including
   omitted incomparable frontier point, dominated claimed frontier, invalid
   arity, disabled non-stutter spec, owner mismatch, secondary cover metadata).
   `core.validate_residual_spec` enforces the same model preconditions.
5. **Held-out duplicate specs.** `_generated_small_specs` deduplicates generated
   descriptions; six generated held-out cases are now six distinct quotient
   specs (seed 3001), cross-checked with zero mismatches.
6. **Claims and docs hygiene.** `R30JNT-11` evidence/status is finalized only
   after quick gate/commit/push; "committed" wording replaced by "stored" until
   final integration; typo fixes (`shared-action`, removed unsupported game
   determinacy phrase, accurate Round-28 `[7,7]` witness comparison).
7. **Checker preservation and negative coverage.** Checker now counts untracked
   files against additive prefixes in addition to `git diff BASE`, validates
   all 7 lane checks, exact frontier metadata/bit profiles/counts, size-6 valid
   families, 18 rejection categories, duplicate-search numbers, source quote
   hash recomputation, BPS metadata, and novelty-matrix count. Contract tests
   assert exact values and standalone tamper/completeness rejections.

## Verified local evidence (candidate)

- `python3 -m experiments.round26_round30.run_all`: 7/7 checks passed
  (`support_characterization` including pure guard example, `unrestricted_frontier`,
  `six_event_optimum`, `round28_crosscheck`, `certificate_verifier`,
  `parametric_chain`, `duplicate_support_scope`).
- Six-event `R=12`, 26 candidate supports/component, cover family counts
  26/325/2600/14950/65780/230230, zero valid sizes 1–5, five valid size 6 per
  component; persisted 6x6 witness replayed with 12 reachable configs => exact
  Pareto `[6,6]`/bits `[3,3]`; independent auditing workers reconstructed the
  spec and replayed the witness with 54/54 checks.
- Unrestricted frontiers exact and completeness-verified for six cases;
  independent frontier audit reproduced profiles/counts/bit profiles/layers and
  all 13 frontier witnesses.
- Round-28 independent exhaustive crosscheck: 10 rows, six distinct generated
  cases, zero mismatches; independence of `exhaustive.py` confirmed by audit.
- Verifier rejects 18/18 tampered categories; independent six-event cover and
  witness audits PASS; Lean direct compile rc=0, 31 theorem/lemma declarations,
  31/31 statement checks, forbidden tokens absent, standard axioms only, chain
  instance nonvacuous.
- Sources: 13 records with per-record caveats and recomputed quote hashes;
  additive Round-29 errata accurate; root historical `claims.tsv` byte-identical;
  preserved Round-26/27/28/29 gates pass.

## Final integration gates

`REPRO_JOBS=16 bash tools/reproduce.sh --quick` has run with exit status 0 on
the remediated candidate: `parallel pytest: 4808 passed across 430 files`,
Lake builds (105 and 41 jobs), NecessaryOrganization Lean checker
`theorem_count=180 overall=PASS`, and all manifests verified. The log is stored
at `notes/round26_round30_quick_gate.txt`. Preserved Round-26/27/28/29 checkers
all pass; Round-30 checker passes with 7 lane checks, 12 claims, 13 sources,
31 Lean declarations/statement checks, and final committed diff has 25 additive paths with 0 untracked paths.

Final independent audit records on committed candidate `aa0d4b6` are stored in
`notes/round26_round30_final_audit_worker.md`: Lean PASS, reproducibility PASS,
source/docs/claims audit found only three documentation items (all remediated),
and post-refresh correctness/verifier and docs/claims audits PASS. The
post-audit documentation/claims commit is verified by
`tools/check_round26_round30.py` and refreshed manifest hashes; final clean
pushed state has 26 additive paths and 0 untracked paths.


## Completion-auditor remediation

After the completion auditor rejected the first submission, Round-30 was
amended to: (i) state and prove Theorem 4 (duplicate-support elimination
without changing other budgets via Round-29 canonical view-set replacement;
canonical exact supports equal distinct view sets), and Theorem 5 (exact
decision criterion for simultaneous attainment of independent component
minima plus the m_i=1 constant-mask corollary); (ii) harden
verify_frontier_summary to derive cutoff 2^|R| from the original residual
quotient and reject solver-supplied mismatched cutoffs (18th corruption
category); (iii) add claims R30JNT-12 and refresh manifest/results/hashes.
