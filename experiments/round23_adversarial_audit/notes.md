# Round-23 independent adversarial audit

Read-only audit of the declared Round-23 lanes:

1. **Hygiene/manifests.** Eight lanes exist; evidence lane Python files use no
   floats/RNG/clock/third-party or sibling imports; every manifest result hash,
   source file hash and claim count matches committed files.  Audit lane reads
   sibling JSON/text only.
2. **Fresh small recomputations.** Independently recomputed C5 scalar code on 32
   states (8 classes, all decode), MAIS alpha=2, the 11-message clique cover on
   2048 states (8 classes, all decode), XOR t=2 classes 4 vs16, the 4-variable
   Zhang–Yeung polymer (`-1`, Shannon-valid), and V8 Ingleton defect `-1`.
3. **Cross-lane consistency/scope.** Separation and separation-audit agree on
   `28/11 > 5/2`, gap `1/22`, clique upper 3; calibration, characterization,
   solver differential and Sun–Jafar source alignment pass.  Notes explicitly
   keep exact `C_infty` open in `[28/11,3]` and record that the 13/5 linear code
   is not independently verified here.  Lean ZY algebraic theorem exposes its
   two classical ZY inequality hypotheses explicitly.  Root historical
   `claims.tsv` keeps 5,612 rows for Rounds 1–22.
4. **Discrepancy ledger.**
   - D-R23-01 resolved: primal solver nonnegativity sign fixed (+x>=0); 12/12
     differential and 5/5 metamorphic pass.
   - D-R23-02 resolved: calibration monotonicity predicate sign fixed;
     ZY-V8 check passes.
   - D-R23-03 qualified: Sun–Jafar linear 13/5 quoted as context only; explicit
     3-bit clique code independently verified.
   - D-R23-04 qualified: Lean `zy_linear_certificate` uses two explicitly named
     Zhang–Yeung inequality hypotheses (classical source), all algebra/Shannon/
     decoder constraints checked; unconditional Lean distributed-XOR persistence
     theorem included.
   - D-R23-05 open preserved: general observation-demand characterization, exact
     C_infty of the 11-message family, arbitrary alphabets/capacities, and
     general non-Shannon/copy-lemma hierarchy remain open.

No blocking unremediated discrepancy was found.  This audit is bounded to the
declared committed lanes and does not claim exhaustive pure-mathematical
verification or priority.
