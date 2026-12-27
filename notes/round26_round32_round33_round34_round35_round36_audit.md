# Round 36 Audit Summary

- 4/4 lane checks; independent verifier reconstructs all 1182 layouts and width-1/2 decision spaces; 20/20 tamper mutations rejected covering unsound deletions, invalid extensions/decisions, incomplete closure/rounds, and inconsistent outcome metadata.
- Width counts verified: 937/835/833 survivors; 825 lossless all retained; 321 operational-impossible all rejected by width 1; 36 unrestricted-only reduced to 8 by width 2; minimal examples and absence certificates checked.
- Lean `CausalBoundedConsistency.lean` compiles directly rc=0 with five public theorems and only propext/Classical.choice/Quot.sound axioms; no placeholders.
- Filtering source audit confirms `decision_filter.py` has none of the forbidden complete-search/label tokens; complete search only post-hoc witness/exclusion evidence.
- Independent adversarial audit findings and resolution, final gate log and manifest hashes recorded after final review in this note.

- Final independent adversarial audit `notes/round26_round32_round33_round34_round35_round36_adversarial_worker_final.md` (target `e32590d`) verdict OK with P2 notes; no P0/P1 substantive defect. Resolved P2s: manuscript w1-example branch count 9 -> 15; verifier witness support check now derives projections from replayed `state_to_q` and optionally checks stored supports; extension detail domains compared to true domains; full-elimination round counts compared to independent iteration counts; absence flags derived/checkable; tamper `bad_subassignment_detail` targets an actual subassignment event. Both adversarial reports plus quick-gate log will be hashed in manifest docs after the final gate run.

- Final gate at commit `ce6c5a8`: quick-gate log persisted (`notes/round26_round32_round33_round34_round35_round36_quick_gate.txt`), 4814 passed/433 files (471.3s), theorem_count=180 overall=PASS, manifests verified; new checker PASS; contract tests 2 passed; preserved Round-26–35 checkers PASS; final adversarial report and quick-gate log hashed in manifest docs_sha256.

- Auditor rejection remediation: added concrete residual/support semantics to CausalBoundedConsistency.lean (GenuineReach/CompatReach/ConcreteViable/boxAt/AllowedFull/FixedCompat and five semantic theorems without hgen); theorem map/checker now 10 public theorems; bounds wording corrected to upper-bound candidate count, memory includes |D| d_max, decision-space construction included in total time; STATUS wording fixed; final2 adversarial audit of this final substantive tree persisted after review.
