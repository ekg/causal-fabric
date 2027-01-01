# Round 2 Program H — H2 foundation toy artifacts

**Foundation:** Current-Supported Maintenance (CSM), a thermodynamic /
steady-current foundation. Main note:
`notes/spontaneous_organization/round2/H2_competing_foundation.md`.

**Note on the shared directory.** This directory also contains H1/OCS artifacts
(`ocs_core.py`, `run_toy.py`, `verify_toy.py`, `tests/test_ocs.py`,
`data/ocs_exact_results.json`, `H1_OCS_README.md`) from the parallel H1 team;
they are documented separately in `H1_OCS_README.md` and are not part of this
H2 artifact set. H2 files are `csm_foundation.py`, `data/raw.json`,
`test_csm_foundation.py` and this README.

**Scope.** Calibration and exact counterexample witnesses only. No spontaneous
formation, generativity, empirical-typicality, physical, quantum or gravitational
claim is made. All quantitative claims are exact rational arithmetic
(`fractions.Fraction`); floats in `data/raw.json` appear only in `*_display`
fields and are never used to certify a claim.

## Files

| file | role |
|---|---|
| `csm_foundation.py` | builds the finite rate laws, computes exact stationary laws / currents / affinities / EPR certificates / committors / MFPTs / absorption times / automorphism groups / lumpability witnesses, runs the exhaustive n=2 and n=3 grids, writes `data/raw.json` |
| `data/raw.json` | committed outputs (exact rational strings; display floats labelled) |
| `test_csm_foundation.py` | exact verification of all committed claims; stdlib runner and pytest compatible |

## Run

```
cd experiments/spontaneous_organization/round2/h_foundations
python3 csm_foundation.py                # rewrites data/raw.json
python3 test_csm_foundation.py           # stdlib runner (13 tests)
python3 -m pytest -q test_csm_foundation.py
```

## Claim map (see main note section numbers)

- Minimality n>=3 for nonzero drive / active current: `minimality.two_state_grid`,
  `minimality.three_state_single_cycle_grid` (note §3.1).
- Minimal driven differentiated model D: `worlds.D_driven` (note §3.2).
- Controls: `S_crystal2`, `E_equilibrium3`, `N_homogeneous_driven`,
  `R1_allpair_geom`, `R2_tree_quench`, `R2b_tree_quench`,
  `D_star_time_reversed` (note §3.3).
- Seven exact counterexamples C1–C7: `counterexamples.*` and `comparisons.*`
  (note §3.4).
- Binary-observer lumpability witness: `comparisons.binary_observer_lumpability_D`
  (note §3.4 C7).

## Exact quantities used in the note

- D: `pi_jump = [13/55, 2/5, 4/11]`, `pi_ctmc = [1/14, 11/14, 1/7]`;
  driven cycle `0->2->1->0` ratio `81/4`; `sigma_jump = (7/55) ln(81/4)`;
  `sigma_ctmc = (1/2) ln(81/4) = ln(9/2)`; committor from damaged state 2 to
  organized 1 before raw 0: `9/10`.
- R2 quench: `pi_ctmc = [9/49, 36/49, 4/49]`, all currents zero, committor `2/3`.
- R2b quench: `pi_ctmc = [1/91, 81/91, 9/91]`, all currents zero, committor `9/10`.
- S crystal: `pi_ctmc = [1/5, 4/5]`, all currents zero.
- N circulation: `pi = [1/3,1/3,1/3]`, `sigma_jump = (6/5) ln 2`,
  `sigma_ctmc = 6 ln 2`, `Aut` transitive (size 3).
