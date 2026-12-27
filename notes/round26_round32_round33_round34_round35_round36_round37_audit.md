# Round 37 Audit Summary

- 4/4 lane checks; generic width filter baseline 1182 -> 937/835/833 exact, zero mismatches; eight serial survivors all width2/3 pass and width4 reject (least rejecting width 4, no full-width survivor); rejection trees/closure/survival certificates independently replayed.
- All 825 full-width lossless total assignments and replayed networks verified; least benchmark-sufficient width 4 (width counts 937/835/833/833/825); no nonlossless full-width survivor; constructive Lean full-width implication proves no semantic gap.
- Lean `CausalArbitraryWidth.lean` compiles rc=0 with 15 public theorems, no placeholders, axioms only propext/Classical.choice/Quot.sound; 5 new theorems include arbitrary-width nesting, total-assignment characterization, and constructive full-width=>genuine-lossless.
- Independent verifier 27/27 adversarial mutations rejected (false minimal widths, invalid extensions/domains/keys, incomplete closure/traces, invalid rejection-tree edges/missing cells, inconsistent saturation metadata); worker harness reproduces baseline/eight outcomes.
- Filtering isolation audit: `width_filter.py` has no complete-search/outcome-label tokens; full-width witnesses/exclusions only post-hoc evidence.
- Final adversarial audit findings and resolution, final quick gate log and manifest hashes recorded after review in this note.

- Final2 adversarial report `notes/round26_round32_round33_round34_round35_round36_round37_adversarial_worker_final2.md` (target 1196e4a) verdict OK with P2 notes; all resolved: 27-mutation count consistency across notes/claims, stage-5 discoveries populated, memory bound includes cached decision lists O(N_k(k+|D|+Rbox)+|D|d_max), rejection children-only tamper added and resource_stats actual new viability evaluations computed/checked. Final quick-gate log at final code commit and manifest hashes finalized after post-fix audit.

- Final3 audit `notes/round26_round32_round33_round34_round35_round36_round37_adversarial_worker_final3.md` (target c70ffbe) verdict OK with notes: all final2 P2s verified resolved; no P0/P1; only report-only dead tree_bad_extension_domain branch (node detail enforcement already catches tampering), left unchanged to preserve audited final code. Quick-gate log at c70ffbe persisted; final3 report and quick-gate log hashed in manifest docs_sha256; checker PASS.
