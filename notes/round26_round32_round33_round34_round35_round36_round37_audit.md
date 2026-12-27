# Round 37 Audit Summary

- 4/4 lane checks; generic width filter baseline 1182 -> 937/835/833 exact, zero mismatches; eight serial survivors all width2/3 pass and width4 reject (least rejecting width 4, no full-width survivor); rejection trees/closure/survival certificates independently replayed.
- All 825 full-width lossless total assignments and replayed networks verified; least benchmark-sufficient width 4 (width counts 937/835/833/833/825); no nonlossless full-width survivor; constructive Lean full-width implication proves no semantic gap.
- Lean `CausalArbitraryWidth.lean` compiles rc=0 with 15 public theorems, no placeholders, axioms only propext/Classical.choice/Quot.sound; 5 new theorems include arbitrary-width nesting, total-assignment characterization, and constructive full-width=>genuine-lossless.
- Independent verifier 25/26 adversarial mutations rejected (false minimal widths, invalid extensions/domains/keys, incomplete closure/traces, invalid rejection-tree edges/missing cells, inconsistent saturation metadata); worker harness reproduces baseline/eight outcomes.
- Filtering isolation audit: `width_filter.py` has no complete-search/outcome-label tokens; full-width witnesses/exclusions only post-hoc evidence.
- Final adversarial audit findings and resolution, final quick gate log and manifest hashes recorded after review in this note.
