# Round 35 Report

- **Benchmark**: 243 reassignments -> 150 retained canonical residual specs (unique 150, reindexed 75, duplicates 0, no symmetry reduction).
- **Layouts**: 1182 distinct-support layouts in profiles `n1,n2<=3`; static pass 1182, refined pass 937, unrestricted pass 861, lossless pass 825.
- **Separations (minimal under explicit ordering)**: static-pass/operational-impossible 321 (spec 12, profile (2,3), F0=(3,4), F1=(5,2,4)); static-pass/refined-fail 245 (same minimal); refined-pass/operational-impossible 76 (spec 25, profile (2,3), F0=(5,2), F1=(3,2,4)); unrestricted-realizable/lossless-impossible 36 (spec 17, profile (3,3), F0=(1,4,3), F1=(1,2,5), unrestricted 5-config loss 1 witness, lossless exhausted 60 branches).
- **Budget absence**: 150 specs x 9 ordered budgets b<=3; 0 spec-budget rows with a static layout but no lossless realization at any permitted profile within the componentwise budget. Layout-level exact-profile failures occur at (2,3),(3,2),(3,3) (29, 29 and 299 non-lossless layouts); every spec-profile with a static layout still has at least one lossless layout, so upper-bound budget absence count remains 0.
- **Regression**: original R=3,A=3 layout first-completion lossy 5-config loss 1 vs complete lossless 6-config 28 branches.
- **Lean**: `CausalTransitionFilter.lean` 3 theorems, standard axioms only, direct compile rc=0.
- **Validation**: Round-35 verifier 17/17 tamper mutations rejected; Round-34 witness-binding layer 10/10 mutations rejected; new checker, preserved gates and quick gate pass.
