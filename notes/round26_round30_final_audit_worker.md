# Round 30 Independent Audit Worker Record

Candidate commit audited: `aa0d4b6b97c9b000ed4b5a374e3f1bf4cf509a50`
(baseline `71970a56bcbf562932b95a81a8696ef1a38ad443`), followed by a post-audit
documentation/claims refresh commit. All workers were read-only; scratch work
was confined to `/tmp`.

## Completed independent audits on committed candidate

1. **Final Lean audit** (`ddc1f660-3044-43db-956b-5a2d494e946a`) — **PASS**.
   Direct `lake env lean` compile rc=0; exactly 31 theorem/lemma declarations;
   theorem map 31/31; no forbidden tokens/custom axioms; independent `#check`
   and `#print axioms` probe had no `sorryAx`; 28 declarations depend only on
   `[propext, Classical.choice, Quot.sound]` and three `chainStep_*` on no
   axioms; nonvacuous Bool chain instance proves real refusal vs readiness;
   substantive declarations non-tautological; manuscript scopes Lean to
   load-bearing implications plus concrete instance, not full solver.
2. **Final reproducibility audit** (`99ed123f-c299-4953-af41-03160d3a47d1`) —
   **PASS**. Clean tree and `HEAD == origin/main == aa0d4b6`; Round-30 checker
   PASS (7 lane checks, 12 claims, 13 sources, 31/31 Lean); preserved
   Round-26/27/28/29 checkers and Round-29 cover verifier PASS; all manifest
   verifiers PASS; shadow-copy reruns of all four Round-26/27/28/29/30 lanes
   produced byte-identical results (Round-30 hash
   `3ccae2ec...b964`, 53131 bytes); quick log shows no failures, `4808 passed
   across 430 files`, Lake 105/41 jobs, `theorem_count=180 overall=PASS`.
3. **Final source/docs/claims/preservation audit**
   (`02b1027d-ac14-4ed3-a00b-ecae1558376a`) — all substantive computational,
   hash, test, source (BPS STACS 88 LNCS 294 pp.334-345 1988 with caveats),
   preservation and quick gates **PASS**; verdict FAIL only for three
   documentation issues (stale pending wording in STATUS/audit, missing
   committed final-audit record path, untraceable "1331" number in R30JNT-01).
   Those were remediated in the post-audit doc/claims refresh; the follow-up
   quick docs/claims audit `cb03929d-1c55-4460-aaff-ee4a753bc220` confirmed
   PASS on all four fixes (STATUS/audit final state, traceable evidence,
   self-Q&A wording fixed, no remaining 1331/stale overclaim/pending text).
4. **Post-refresh substantive correctness/verifier audit**
   (`a2b4922e-8a16-4ca1-9e03-76ba6fe80ed3`) — **PASS substantive**; checker
   only failed at audit time because the five doc/claims changes were not yet
   manifest-refreshed/committed (manifest refresh and commit performed after
   this audit). Re-verified 7/7 lane checks, six-event `[6,6]`/cover/witness
   values, six frontier rows with bits/counts/completeness flags,
   duplicate-search counts 6012/5904/108/63296/144/0, all 18 verifier
   rejections plus live certificate-verifier and malformed-spec rejection;
   core/verifier/lab/duplicate_search/test modules compiled cleanly with no
   substantive errors.

Two earlier long-running final workers attempted open-ended exhaustive
all-profile multiprocessing (`c65271dd-...`, `0d8fb647-...`) and were
interrupted after their partial logs showed no discrepancies; the focused
replacement final audits above completed and are the final coverage record.

## Earlier iterative audits that drove remediation

- Source/novelty audit found the Bruschi–Pighizzini–Sabadini year/venue error
  (2006 online deposit vs original STACS 88 1988) and missing per-record
  metadata caveats; corrected and re-verified against DOI/DBLP/Crossref.
- Final adversarial audit and claims audit found duplicate-support finite
  evidence lacked a committed executable artifact and held-out generated cases
  duplicated one spec; added `duplicate_search.py`/7th lane check and
  deduplicated generated cases to six distinct specs.
- Verifier trust-boundary audit found `verify_frontier_summary` did not check
  completeness, `verify_cover_lower_bound` ignored secondary fields, and
  disabled-stutter/profile-arity validation was missing; hardened verifier with
  down-set+cutoff/layer completeness, full field/digest comparison,
  well-formedness/stutter/arity/owner checks and 18 corruption categories.
- Adversarial theory audit found profile-semantics ambiguity (reachable local
  states vs dead states) and documented Round-28 dead-state convention gap;
  fixed manuscript/claims/code validation and recorded exploratory dead-state
  quantification.
- Independent workers verified six-event R=12, 26 candidate supports/component,
  cover counts 26/325/2600/14950/65780/230230, 0 valid sizes 1–5, 5 valid size
  6/component, 6x6 witness with 12 reachable configs (54/54 checks), all six
  frontier rows/counts/bit profiles/layers and 13 frontier witnesses, Lean
  nonvacuity/axioms, Round-28 exhaustive independence, and duplicate-support
  bounded negative domains. Exploration records (non-normative) are in
  `notes/round26_round30_exploration_notes.md` and
  `notes/round26_round30_duplicate_worker.md`.


## Post-completion-auditor remediation record

The completion auditor rejected the initial aa0d4b6/76e3b1e submission for
two reasons: duplicate-support determination was left open/conjectural, and
verify_frontier_summary trusted a solver-supplied cutoff without checking it
equals 2^|R|. Both were fixed in the follow-up revision: Theorems 4 and 5
answer the two requested determinations, and the verifier now rejects cutoff
mismatch (18th tamper category). The final committed tree is re-verified by
the Round-30 checker, preserved gates/quick gate, and independent re-audit.
