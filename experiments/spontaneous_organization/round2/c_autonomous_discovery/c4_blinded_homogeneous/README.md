# C4 — Blinded homogeneous discovery (Round 2, Program C)

Protocol: `C4-R2-1.0`. **Written before generation/reveal:** `prereg.json`
(SHA256 `8ab46c36...b53eac`, mtime 2027-01-01 08:14:07 UTC) and
`PREREGISTRATION.md` (mtime 08:08:33 UTC) both predate the first generator
output (`data/public/L2/train.json`, 08:14:40 UTC), observer commitment
(`data/predictions/L2/predictions.json`, 08:14:48 UTC), reveal (08:14:59 UTC)
and evaluation (`data/results.json`, 08:15:41 UTC). See `evidence_record.md`
for the timeline and the shared-directory relocation note.

## What was run

A preregistered, procedurally blinded, homogeneous pair-event discovery study:
- **Worlds.** Finite binary pair-event `U=(n,E,K,x0)`, n in {4,5,6}, one
  swap-equivariant uniform pair kernel K (no site/index/degree/root/role/target
  dependence), supplied connected edge set E, uniform edge selection; no
  damage/decay/repair, no generated connectivity, no physical lift.
- **Train (108).** 9 simple rules (8 deterministic G36-subset rules +
  `noisy_stay`) x {cycle,complete} x n{4,5,6} x {allzero,one_active}; public
  observations + all 7 target labels.
- **Held-out queries (216).** Axis A rule-shift (6 heldout rules on training
  topologies, 72), axis B topology-shift (6 training rules on heldout
  path/star/grid2x3/K33, 96), axis C both-shift (3 heldout rules x heldout
  topologies, 48). Held-out rules: voter, split, biased_voter, noisy_copy1,
  and two seeded random G36 structural kernels. Query truth sealed.
- **Matched nulls (432).** For every query, same n/E/x0/action count with
  random-reset and static-identity kernels; public observations released,
  truth sealed.
- **Blinding/horizon.** Public query data contain only states, anonymized
  action outcomes and initial state; sites and action indices independently
  permuted per world. Primary public horizon L=2 (all states reachable in
  <=2 events, exact outcomes for states at distance <2); sensitivity L=1,3.
- **Discovery.** Stdlib-only `observer.py`: 16 public-only site/action-invariant
  features; greedy CART depth-2 threshold tree per target/horizon trained on
  the 108 public train worlds; majority/depth-1/20 label-shuffled baselines;
  committed predictions + SHA256 before reveal.
- **Targets (exact full-chain terminal SCCs).** Primary `DYN`: reachable
  terminal SCC size>1 all of whose states are mixed. Secondary `FROZEN`, `PN`,
  `CORE`, `ACTIVE`, `GEN_INC`, `GEN_UNIFORM`.
- **Roles.** `generate.py` (G) -> `observer.py` (M) -> `reveal.py` ->
  `evaluate.py` (E, frozen before reveal). Single research-worker agent holds
  all scripts: **procedural/directory blinding, not independent human teams**.

## Exact headline results

Full details: `data/results.json`; raw per-world trajectories:
`data/trajectories.json`; accessible figures + hash-checked
`data/visualizations/metadata.json`.

| Preregistered item | Outcome |
|---|---|
| **H1 primary** (`DYN`, L=2, 216 queries) | **FAIL.** 23 positives / 193 negatives. Tree collapsed to constant negative leaf (no split improved training error below 14/108); accuracy 0.893518 = majority 0.893518, balanced accuracy 0.500, TP=0, FN=23. |
| **H2 shift ordering** | **NOT SUPPORTED.** Axis accuracy: A rule-shift 0.888889 (8 positives), B topology-shift 0.843750 (15 positives), C both-shift 1.000000 (0 DYN positives; vacuous). Preregistered `B >= A` and `C <= min(A,B)` fails because B < A and vacuous C = 1. |
| **H3 nulls/controls** | **SUPPORTED.** Random-reset nulls: ACTIVE true 216/216, DYN true 0/216. Static-identity nulls: DYN 0/216, FROZEN 108/216 exactly the 108 one-active initials. 432/432 matched controls identical in n, edges, action count and initial state. Label-shuffle mean DYN accuracy 0.893518 <= majority 0.893518. Observer DYN false positives on nulls: 0 (all-negative tree). |
| **H4 ambiguity** | **NOT SUPPORTED.** Canonical L=2: 162 groups, 14 collision groups, max group 12, mean compatible hidden-world set 1.333, **0 opposite-label groups for any target**. L=1: 145 groups, 25 collision groups, 4 opposite-DYN groups (split vs random_structural_a/b on cycle5/complete). Preregistered "at least one L2 opposite-DYN group" fails; L2 observations disambiguate all L1 opposite-label collisions in this corpus. |
| **H5 measurement sensitivity** | **SUPPORTED.** Query target positives: ACTIVE 148, GEN_INC 130, PN 52, CORE 29, FROZEN 29, DYN 23, GEN_UNIFORM 14. ACTIVE=true & DYN=false in 125/216 queries; PN=true & DYN=false (FROZEN) in 29; CORE true & DYN false 29. Random-reset nulls: ACTIVE=216 and GEN_INC=216 while DYN=PN=0 (scalar trap). |

### Observer scores (exact counts; 216 queries)

| Target | L1 acc / bal (`TP,FP,FN,TN`) | L2 acc / bal | L3 acc / bal |
|---|---|---|---|
| DYN | 0.8935 / 0.500 (`0,0,23,193`) | 0.8935 / 0.500 (`0,0,23,193`) | 0.9167 / 0.858 (`18,13,5,180`) |
| PN | 0.8194 / 0.651 (`17,4,35,160`) | 0.8611 / 0.712 (`22,0,30,164`) | 0.8935 / 0.779 (`29,0,23,164`) |
| FROZEN | 0.9120 / 0.672 (`10,0,19,187`) | 0.9352 / 0.759 (`15,0,14,187`) | 0.9815 / 0.931 (`25,0,4,187`) |
| CORE | 0.9120 / 0.672 (`10,0,19,187`) | 0.9352 / 0.759 (`15,0,14,187`) | 0.9815 / 0.931 (`25,0,4,187`) |
| ACTIVE | 1.000 / 1.000 (`148,0,0,68`) | 1.000 / 1.000 | 1.000 / 1.000 |
| GEN_INC | 0.8796 / 0.900 (`104,0,26,86`) | 0.9491 / 0.958 (`119,0,11,86`) | 0.9907 / 0.992 (`128,0,2,86`) |
| GEN_UNIFORM | 0.9352 / 0.500 (`0,0,14,202`) | 0.9352 / 0.500 | 0.9352 / 0.500 |

Training `GEN_UNIFORM` positives = 0/108, so the tree cannot learn it; heldout
queries contain 14 positives, all missed. Majority baseline for GEN_INC is a
tie (54/108) and predicts abstention (`accuracy=null`); no single best stump is
reported as a claim. DYN L3 catches 18/23 positives (flipboth 7/7, swap 7/8,
split 4/8) with 13 false positives (split 9, random_structural_a 4), balanced
0.8576, but accuracy margin over majority is only +0.023 < +0.10, so H1 would
still fail under the preregistered rule even at L3.

### Null and matched-control details

- Matched-resource verification: `pairs_checked=432`, matched n=432,
  action_count=432, edges=432, initial_state=432.
- Paired query-vs-random_reset truth for DYN: `qT_nF=23`, all other cells 0;
  for PN: `qT_nF=52`; for ACTIVE: `qT_nT=148`, `qF_nT=68` (all 68 all-zero
  queries false, null true). Random-reset destroys non-consensus recurrent
  organization while making broad ACTIVE/GEN_INC true.
- Paired query-vs-static truth for PN: `qT_nT=38`, `qT_nF=14`, `qF_nT=70`,
  `qF_nF=94`; static identity preserves only 38/52 PN queries and creates 70
  PN=false->true static frozen states. FROZEN paired: `qT_nT=19`, `qT_nF=10`,
  `qF_nT=89`, `qF_nF=98`.
- Null observer scores at L2: random-reset DYN/PN/CORE/GEN_UNIFORM accuracy
  1.0 (all-negative predictions, all truth negative); ACTIVE 1.0 (all true).
  Static nulls PN/CORE/ACTIVE accuracy 1.0 (`TP=108,TN=108`); DYN 1.0
  (all-negative). These null accuracies are partly definitional/trivial and
  are not evidence of discovery.

### Ambiguity and representative trajectories

- Full collision groups: `data/ambiguity_groups.json`. At L2 the 14 collision
  groups are metadata ambiguity with consistent labels (e.g., 12 all-zero
  path/star worlds from all0/biased_voter/copy1/etc.; 3-world static/frozen
  groups). Opposite-label collisions appear only at L1 (4 DYN groups; 6 any
  target). No L2/L3 opposite-label collision for any of the 7 targets.
- Trajectories: all 648 query+null worlds retained in
  `data/trajectories.json` with every reachable terminal SCC, shortest exact
  positive-probability witness word/path/probability plus a labelled 12-step
  illustrative lexicographic continuation; truth recomputation mismatch = 0.
  Representative worlds selected by fixed rule: formation q0192
  (split/star5/allzero; witness 4, DYN=false, FROZEN=true), maintenance q0139
  (swap/path5/one_active; witness 0, DYN=true), static q0081
  (stay/star5/one_active; witness 0, DYN=false, FROZEN=true), noisy q0164
  (noisy_stay/grid2x3/allzero; witness 0, DYN=false), failure q0103
  (all0/K33/one_active; witness 1, DYN=false), matched random-reset null c0384.
- Figures: `target_sensitivity.svg`, `observer_accuracy.svg`,
  `family_breakdown.svg`, `trajectories.svg`; metadata check PASS.

## Honest interpretation and scope limits

- The preregistered **primary hypothesis failed**: at L2 the depth-2 tree found
  no training split beating the 94/14 negative majority for DYN and predicted
  constant negative. Held-out DYN positives (23/216=10.65%) are driven by
  `split` on complete/odd-cycle5 (8), `swap` one-active (8), `flipboth` (7);
  L2 public features in training did not isolate them. L3 learns a mixed/constant
  feature split and achieves balanced 0.858 but only +2.3pp accuracy over an
  89.35% majority baseline.
- **Measurement/target sensitivity is large:** on the same 216 queries the
  broad ACTIVE definition marks 148 positive and GEN_INC 130, while DYN marks
  23; 125 ACTIVE-positive queries are not DYN. Random-reset nulls are
  100% ACTIVE and 100% GEN_INC yet 0% DYN/PN/CORE/FROZEN. Any scalar activity
  or "increasing active support" measure would call static/noise worlds
  organized.
- **Ambiguity is horizon-dependent and label-consistent at L2 in this corpus:**
  L1 admits 4 opposite-DYN collisions (split vs random_structural kernels on
  complete/cycle5); L2 resolves them. Complete public observations still leave
  substantial metadata ambiguity (mean compatible set 1.333; max group 12) even
  when target labels agree.
- **Null/model comparisons:** observer trees for PN/CORE/ACTIVE/GEN_INC track
  target definitions and generalize to matched nulls, but these definitions
  are broad/trivial; the only non-consensus dynamic target DYN did not learn at
  primary horizon. Label-shuffled null is uninformative for DYN because the
  true tree is constant.
- **Scope:** finite binary n<=6, supplied topology only, no damage/decay,
  repair, self-maintenance, generativity-from-nothing, cumulative or unbounded
  organization; no physical/quantum/gravity/agency/selection claim. Single
  agent procedural blinding, not independent teams. No audit loop run.
- **Prereg design lessons (post-hoc, not used to re-score):** H1's +0.10
  accuracy margin over an 89.35% majority baseline is very stringent; H2's
  combined-shift set had 0 DYN positives making the accuracy inequality
  vacuous; the balanced-accuracy convention in `evaluate.py` assigns recall of
  the single present class when one class is absent (affects reported balanced
  values for single-class subsets such as C_both_shift; exact counts are
  primary). These are retained as design/measurement ambiguities, not patched
  post hoc.

## Files / reproducibility

```
python3 -m pytest tests/test_c4.py -q
python3 generate.py
python3 observer.py --public data/public/L1 --out data/predictions/L1
python3 observer.py --public data/public/L2 --out data/predictions/L2
python3 observer.py --public data/public/L3 --out data/predictions/L3
python3 reveal.py
python3 evaluate.py
python3 evaluate.py --check-vis
python3 supplemental_ambiguity.py
```

- `prereg.json`, `PREREGISTRATION.md` — preregistered design/hypotheses.
- `world.py`, `generate.py`, `observer.py`, `reveal.py`, `evaluate.py`,
  `supplemental_ambiguity.py`, `tests/test_c4.py`.
- `data/public/L{1,2,3}/{train,queries,nulls}.json` — public observations
  (labels only in train); `data/hidden/` sealed; `data/revealed/` post-reveal;
  `data/predictions/L{1,2,3}/` predictions+commitments; `data/results.json`;
  `data/trajectories.json`; `data/ambiguity_groups.json`;
  `data/visualizations/`.
- `LITERATURE.md`, `evidence_record.md`, `claims.tsv`, `dispositions.md`,
  `manifest.json`.
