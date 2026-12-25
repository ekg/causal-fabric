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
| `round23_solvers` | independent primal/dual exact LP solvers 12-case differential, negative coverage witness, 5 metamorphic checks, CAT-01..10 | 4 checks, 2 tests, 4 claims |
| `round23_adversarial_audit` | hygiene/manifest scan, fresh small recomputations, scope/cross-lane audit, discrepancy ledger D-R23-01..05 | 1 check, 1 test, 4 claims |

Total Round-23 claim rows: 34; all new manifests/results/source hashes generated;
`claims_round23.tsv` merged locally without altering the historical 5,612-row
root `claims.tsv` (Rounds 1–22 preserved).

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

- `proofs/lean_mathlib/NecessaryOrganizationMathlib/Round23.lean` adds four
  public theorems: `distributed_xor_card_lower`, `distributed_xor_cost_lower`,
  `common_source_xor_upper` (unconditional all-t 2t vs t), and
  `zy_linear_certificate` (exact 11H-28 algebra from explicit Shannon, decoder
  equalities and two explicitly named Zhang–Yeung inequality hypotheses).
- Mathlib checker `tools/check_necessary_organization_mathlib_lean.py` probes
  20 public theorems across 11 modules; 9/9 PASS, allowed axiom footprint
  `{propext, Classical.choice, Quot.sound}`, no `sorry`/`admit`/custom axiom.
- New `tools/check_round23_all.py` verifies all eight Round-23 lane manifests,
  claims union, tests presence and historical root-claims preservation; invoked
  from the existing `check_necessary_organization_lean.py` quick contract.

## Sources and audit

Sun–Jafar arXiv:1303.7000 PDF sha256 `24466360...`, source tar `8278fb0c...`,
figure PDF `91b40b80...`; ZY 1998 PDF `4f61aae8...`, DFZ 2011 PDF
`0e46a170...`, Boston–Nan 2020 PDF `287d7286...`, Vámos secondary page
`2323839a...`.  Caveats: arXiv v1; Fig.1(c) read manually from rendered image;
PDF math glyphs garbled for ZY; Ingleton/Vámos originals not retrieved; 13/5
linear code not independently verified.  Audit recomputations and discrepancy
ledger D-R23-01..05 recorded; no blocking unremediated discrepancy.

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
(180 public theorem probes), pinned Mathlib-backed checker 9/9 PASS (20 public
theorem probes, 11 modules), Round-23 lane suite 6/6 PASS (66 manifest/source
hash entries, 34 merged claims), all historical manifests verified
(Round-22 hashes 121 etc.).  To accommodate the eight new Round-23 test files,
the existing Round-18 snapshot counters were refreshed in
`experiments/round18_{heterodox7,source_novelty2,reconciliation_audit}`;
root Round-1–22 claims (5,612 rows) and historical manuscripts/audit rows were
preserved unchanged.
