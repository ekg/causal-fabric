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
   keep exact `C_infty` open in `[28/11,3]`; the paper's 13/5 linear upper
   construction is not independently verified, while Lean `Round23Linear`
   proves the unconditional linear lower bound `13t<=5H` via Ingleton.
   `Round23Model` formalizes the operational observation/demand model,
   coverage iff and disjoint exact cost; `Round23` proves all-t distributed XOR
   persistence; no abstract ZY hypotheses remain in Lean (the arbitrary
   nonlinear ZY lower bound is exact-certified in the Python separation lanes
   with classical ZY cited).  Root `claims.tsv` has 5,655 rows with all 5,612
   historical Rounds 1–22 rows preserved.
4. **Discrepancy ledger.**
   - D-R23-01 resolved: primal solver nonnegativity sign fixed (+x>=0); 12/12
     differential and 5/5 metamorphic pass.
   - D-R23-02 resolved: calibration monotonicity predicate sign fixed;
     ZY-V8 check passes.
   - D-R23-03 qualified: Sun–Jafar linear 13/5 upper construction not
     independently verified; Lean proves unconditional linear lower bound 13/5;
     explicit 3-bit clique code independently verified as upper 3.
   - D-R23-04 qualified (historical): initial Lean `zy_linear_certificate`
     exposed two classical ZY hypotheses; preserved as pre-remediation record.
     Post-audit D-R23-07 removed it and replaced it with unconditional
     `Round23Model`/`Round23Linear` theorems.
   - D-R23-05 open preserved: general observation-demand characterization, exact
     C_infty of the 11-message family, arbitrary alphabets/capacities, and
     general non-Shannon/copy-lemma hierarchy remain open.
   - D-R23-06 resolved: corrected inverted C_infty scope predicate and replaced
     arithmetic-only swap check with model-level adjacent-swap schedules
     verifying initial/final occupancy and exact 2tL bit-crossings.
   - D-R23-07 resolved: added `Round23Model` (finite distributed observations,
     heterogeneous demands, t-fold local maps, weighted ceiling cost, `CtCeil`,
     `Cinfty`, tiers, coverage iff, disjoint exact cost) and `Round23Linear`
     (operational linear profile reduction, subspace Ingleton, unconditional
     `13t<=5H`), removing abstract `hzy` hypotheses from `Round23.lean`.

No blocking unremediated discrepancy was found.  This audit is bounded to the
declared committed lanes and does not claim exhaustive pure-mathematical
verification or priority.
