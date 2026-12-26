# Round 36 Audit Summary

- 4/4 lane checks; independent verifier reconstructs all 1182 layouts and width-1/2 decision spaces; 20/20 tamper mutations rejected covering unsound deletions, invalid extensions/decisions, incomplete closure/rounds, and inconsistent outcome metadata.
- Width counts verified: 937/835/833 survivors; 825 lossless all retained; 321 operational-impossible all rejected by width 1; 36 unrestricted-only reduced to 8 by width 2; minimal examples and absence certificates checked.
- Lean `CausalBoundedConsistency.lean` compiles directly rc=0 with five public theorems and only propext/Classical.choice/Quot.sound axioms; no placeholders.
- Filtering source audit confirms `decision_filter.py` has none of the forbidden complete-search/label tokens; complete search only post-hoc witness/exclusion evidence.
- Independent adversarial audit findings and resolution, final gate log and manifest hashes recorded after final review in this note.
