# Evidence record — Lane E Team 1

All values below are exact from `data/results.json`; integer BFS counts,
exact `Fraction` probabilities and exhaustive enumerations.  No Monte Carlo
sampling is used in this lane.

## Artifacts

- `model.py`, `observers.py`, `controls.py`, `build_study.py`, `run_all.py`,
  `verify_e_cumulative.py`, `test_e_cumulative.py`, `visualize.py`.
- `data/results.json` (schema `spontaneous_organization_lane_e_cumulative_v1`),
  `data/trajectories.json`, `manifest.json`.
- `figures/signature_matrix.svg`, `figures/cost_scaling.svg`,
  `figures/metadata.json`.
- `report.md`, `README.md`, `literature_evidence.md`, `claims.tsv`,
  `dispositions.md`, `PROTOCOL_DEVIATION.md`.
- Program report: `notes/spontaneous_organization/programs/E_cumulative_team1.md`.

## Commands and exact result lines

1. `python3 -m experiments.spontaneous_organization.lanes.e_cumulative.run_all`
   -> `{"claims": 6, "counterexamples": 9, "lane": "E_cumulative",
   "results_sha256": "84b7a4959e8dda7fd20e6826145eee56c6aa5bf1e60397ad59a045c9a864bc22",
   "signatures": ["accumulation_cumulative", "replication", "computation",
   "differentiation", "open_ended_generativity"]}` (the hash is recorded in
   `manifest.json`; rerun of `run_all` updates manifest).
2. `python3 -m pytest -q experiments/spontaneous_organization/lanes/e_cumulative/test_e_cumulative.py`
   -> `16 passed`.
3. `python3 experiments/spontaneous_organization/lanes/e_cumulative/verify_e_cumulative.py`
   -> `"verifier": "PASS"` with checks: manifest hashes, mode summaries n6 K5,
   chain vs copies n5 K4, placement effect variation, retention breadth and
   recovery, dependency shuffle K3..K6, random schedule probabilities, Mealy
   residual and traces, open family d1..d6, fixed saturation.
4. `python3 experiments/spontaneous_organization/lanes/e_cumulative/visualize.py --check`
   -> `{"check": "PASS", "figures": 2}`.
5. `python3 -m py_compile experiments/spontaneous_organization/lanes/e_cumulative/*.py`
   -> exit 0.

## Key exact values

- Mode summaries `n=6,K=5` (state space 46656): cumulative 484 reachable / 97
  full-terminal / max distinct 5 / max effect 3; cumulative_copy 790 / 241 /
  5 / 4; replication 64 / 1 / 1 / 1; differentiation 46656 / 15625 / 5 / 5;
  retention_ablation 42560 / 11529 / 5 / 5. `terminal_equals_full=true` all.
  `n=5,K=4` cumulative: 160 reachable, 39 full; `n=5,K=5`: 162 / 41.
- `n=6,K=5,k=3` chain `[1,2,3,0,0,0]` vs copies `[1,1,1,0,0,0]`, both cost 3:
  chain effect `[1,4]`, novel `{4}`, target4 cost 1 vs raw4 (gain 3), target5
  cost 2 vs raw5 (gain 3); copies effect `[1,2]`, novel `{2}`, target4 cost 3
  vs raw4 (gain 1). Bundle behavior profiles at b=1: 4 chain vs 2 copies,
  4 organized-only; type observer ties 2 vs 2. Frontier chain max4 vs raw1
  (gain3) vs copies2 (gain1); max distinct b1 = 4; repair all 1.
- Retention ablation breadth costs `[1,3,6,10,15]` vs cumulative `[1,2,3,4,5]`
  for `{1..k}`, k=1..5; label-sum potential proof; cumulative exact
  single-site recovery all 1, retention packed witness max recovery
  `[1,2,3,4,5]`; single type-k product next cost 1 vs raw k+1 (gain k),
  `sustained_novel_b1=[]` vs cumulative `[k+1]`; cost-conditioned distinct
  types at budget5: cumulative 5, retention 2 (retention 5 at budget15).
- Placement: `n=5,K=4` 8 multisets with effect variation; example `[1,1,2]`
  `[1,1,2,0,0]` cost3 effect `[1,3]` vs `[1,0,1,2,0]` cost3 effect
  `[1,2,3]`.
- Dependency rewire: K=3 1/9; K=4 2/64; K=5 6/625; K=6 24/7776 = 1/324; full
  count `(K-2)!`; histograms in `data/results.json`.
- Uniform random constructive schedule exact: n=5,K=4 event-instances
  P(contains4)=299/9000, P(all type1)=6431/81000, E[max]=2.196271604938272,
  39 terminal all full; n=5,K=5 P(contains5)=1/300; n=4,K=4 P(contains4)=1/48.
- Mealy M4: residual functions 4 from every start state; output alphabet
  `[0,1]`; distinct traces L=0..10 = 1,2,3,5,9,16,29,52,93,166,296.
- Open family d=1..6: chain cost d; next cost 1 vs raw d+1; gain d; novel
  `{d+1}`; new targets b1 `[d+1]`, b2 `[d+1,d+2]`; frontier gain d; breadth
  cost d+1; reachable states 18,54,162,486,1458,4374. Fixed K=5,n=6 saturates:
  novel `[2],[3],[4],[5],[]`; `saturates=true`.

## Literature (full details in `literature_evidence.md`)

Primary/review texts fetched: Tennie et al. 2009 (PMC2865079); Lewis & Laland
2012 (PMC3385684); Mesoudi & Thornton 2018 (PMC6015846); Kempe et al. 2014
(PDF); Banzhaf et al. 2016 (PDF); Bedau et al. 1998 (PDF); Sharma et al. 2023
(PMC10567559); Hordijk & Steel 2018 (MDPI Life 8(4):62); Sayama & Nehaniv 2025
(arXiv:2402.03961v2 HTML); Lehman & Stanley 2011 (PDF).  Hordijk & Steel 2004
primary PDF returned HTTP 503 (its unique maxRAF statement is quoted from the
2018 review §5); Moore 1962 criterion quoted from Sayama & Nehaniv §2.1.

## Residual risks

See `report.md` §10 and `dispositions.md`: declared finite prototype, not
homogeneous discovery world; observer-relative finite novelty; supplied
open-family schema; fixed finite alphabet saturation; specific uniform
schedule weights; Hordijk 2004 theorem number unverified; no physical lift.
