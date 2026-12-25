# Round-23 report — Distributed observations, heterogeneous demands, and a Shannon-surviving gap

Starting snapshot: clean `512b0ec` (post-audit Round-22 approval).

## Delivered lanes

| Lane | Main exact output | Checks/tests |
|---|---|---|
| `round23_foundations` | finite observation/demand model, block subadditivity, cut bounds, entropy tiers, XOR/linear heterogeneous demand calibration | 5 checks, 3 tests, 6 claims |
| `round23_characterization` | coverage iff theorem exhaustive `n=2`, disjoint single-demand exact cost, 3-cycle fractional collapse, XOR 2t vs t | 4 checks, 3 tests, 5 claims |
| `round23_separation` | 11-message Sun–Jafar instance; 4096-mask Shannon witness 5/2; exact ZY combination 28/11; 3-bit clique code; gap 1/22 | 4 checks, 4 tests, 6 claims |
| `round23_separation_audit` | no-sibling-import independent reimplementation of h/T/ZY/clique certificates | 1 check, 1 test, 1 claim |
| `round23_calibration` | C5 5/2 vs2, XOR, triangles, ZY=-1, V8 Ingleton=-1, 2tL swap/layout gap2 | 4 checks, 2 tests, 5 claims |
| `round23_sources` | Sun–Jafar PDF/source hashes, ZY/DFZ/Boston–Nan/Vamos records and caveats | 4 checks, 1 test, 3 claims |
| `round23_solvers` | independent primal/dual exact LP solvers 12-case differential, 10-case operational differential, 260-case coverage enumeration, 5 metamorphic checks, mechanically cross-checked CAT-01..10 | 6 checks, 2 tests, 4 claims |
| `round23_adversarial_audit` | hygiene/manifest scan, fresh small recomputations, scope/cross-lane audit, discrepancy ledger D-R23-01..07 | 1 check, 1 test, 4 claims |

Total Round-23 claim rows: 34; all new manifests/results/source hashes generated;
`claims_round23.tsv` merged with the 9 Mathlib MM claims and all 5,612 historical
rows into root `claims.tsv` (5,655 rows; Rounds 1–22 rows/IDs preserved).

## Central result

Explicit operational 11-message family has:
- Shannon relaxation witness value `5/2` (all 8,386,560 submodularity pairs and
  all decoder/source constraints verified exactly);
- exact Zhang–Yeung linear-combination lower bound `28/11` for every deterministic
  nonlinear zero-error t-block code;
- explicit 3-bit clique-cover broadcast verified over all 2048 states, giving
  `C_infty <= 3`;
- strict Shannon-surviving gap `28/11 - 5/2 = 1/22 > 0`.
Exact `C_infty` remains open in `[28/11,3]`; no overclaim.

## Formal correspondence

- `proofs/lean_mathlib/NecessaryOrganizationMathlib/Round23Model.lean` formalizes
  the Round-23 finite observation/demand model, local encoders, demands,
  weighted ceiling cost, `CtCeil`, `Cinfty`, relaxation tiers, and proves
  `coverage_iff` and exact `single_demand_disjoint_lower/upper`.
- `Round23.lean` proves unconditional all-t distributed XOR alphabet/cost lower
  `2t` and common-source upper `t`.
- `Round23Linear.lean` defines the 11-message linear operational model, proves
  its operational-to-conditional-rank profile reduction, subspace Ingleton
  inequality `ingleton_subspaces`, and unconditional linear lower bound
  `linear_separation_lower` (`13t<=5H`, rate `>=13/5>5/2`); no unproved
  inequality hypotheses remain in Lean.
- Mathlib checker `tools/check_necessary_organization_mathlib_lean.py` probes
  28 public theorems across 13 modules; 9/9 PASS, allowed axiom footprint
  `{propext, Classical.choice, Quot.sound}`, no `sorry`/`admit`/custom axiom.
- New `tools/check_round23_all.py` verifies all eight Round-23 lane manifests,
  claims union, tests presence and historical root-claims preservation; invoked
  from the existing `check_necessary_organization_lean.py` quick contract.

## Sources and audit

Sun–Jafar arXiv:1303.7000 PDF sha256 `24466360...`, source tar `8278fb0c...`,
figure PDF `91b40b80...`; ZY 1998 PDF `4f61aae8...`, DFZ 2011 PDF
`0e46a170...`, Boston–Nan 2020 PDF `287d7286...`, Vámos secondary page
`2323839a...`.  Caveats: arXiv v1; Fig.1(c) read manually from rendered image;
PDF math glyphs garbled for ZY; Ingleton/Vámos originals not retrieved; the
paper's 13/5 linear upper code is not independently verified, while Lean proves
the matching unconditional linear lower bound 13/5 via Ingleton; DFZ provides
auxiliary-variable/copy-lemma context only.  Audit recomputations and discrepancy
ledger D-R23-01..07 recorded; no blocking unremediated discrepancy.

## Open frontier and novelty

General observation-demand characterization, exact `C_infty` of the 11-message
family, arbitrary alphabets/capacities, overlapping observations, general
non-Shannon/copy-lemma hierarchy and nonlinear/linear separations remain open.
Classical C5, triangle, MDS/fractional cover, ZY, Ingleton/Vámos and locality
are prior art; Round-23 contribution is scoped exact synthesis/certification;
no priority or completed-theory claim.

## Final verified snapshot

`REPRO_JOBS=16 bash tools/reproduce.sh --quick` exits 0: **4,736 tests
passed across 400 files**, historical Mathlib-free Lean checker 9/9 PASS
(180 public theorem probes), pinned Mathlib-backed checker 9/9 PASS (28 public
theorem probes, 13 modules), Round-23 lane suite 6/6 PASS (66 manifest/source
hash entries, 34 merged claims), all historical manifests verified
(Round-22 hashes 121 etc.).  Historical provenance snapshots/results were
refreshed only where changed root documents/claim totals or test counters are
hashed, preserving all 5,612 Rounds 1–22 claim rows and historical audit rows
unchanged.
