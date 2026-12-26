# Round 31 Additive Errata for Round-30 Secondary Notes

*Additive note; no Round-30 historical file is modified. Baseline: approved
Round-30 commit `141badebba4cd7309f5813a6e07a44137e552f8e`.*

The authoritative Round-30 manuscript and claims are consistent with Round-30
Theorem 4 (duplicate elimination without changing *other* budgets via
canonical view-set replacement), claims `R30JNT-01..12`, and the 18-category
verifier. Several secondary Round-30 notes retained earlier wording:

- `notes/round26_round30_adversarial.md` items 7–8 and its open-questions list
  still describe universal duplicate elimination as open/conjectural;
- `notes/round26_round30_report.md` and `STATUS.md` refer to
  `R30JNT-01..11` (omitting `R30JNT-12`);
- `sources/round26/round30/source_validation.json` novelty matrix row on
  duplicate-support states says no general elimination is assumed.

Round-31 supersedes this secondary wording for the exact quantifier: duplicate
states in any chosen component can always be eliminated without changing any
other component's budget by canonical view-set replacement (Theorem 4), while
the replacement component's own count is bounded by `2^R` and may change.
Round-30's authoritative manuscript, claims, verifier and manifest were not
modified; this note is the reconciliation record.
