# Evidence record — C4 preregistered blinded homogeneous discovery

Date (UTC): 2027-01-01. Worker: `research-worker`. No audit loop; validation is
implementation-contract checking only. All artifacts are under
`experiments/spontaneous_organization/round2/c_autonomous_discovery/c4_blinded_homogeneous/`
(hereafter `C4/`) except the required report note. No staged files.

## 1. Preregistration and chronology (honest provenance)

- `PREREGISTRATION.md` written 2027-01-01 08:08:33 UTC (mtime), SHA256
  `d6d6db63b85a29ce0daaa9a89e6eed80723ccd28d88fe855fe20f765e57562f6`.
- `prereg.json` drafted before generation, later relocated into the isolated
  `C4/` subdirectory after a shared-directory collision with concurrent
  Program-C workers (see §8); relocated file mtime 2027-01-01 08:14:07 UTC,
  SHA256 `8ab46c368de9815d5a9fe089de768729592eb760be4a2e692abb655223b53eac`.
- Generator output first written 08:14:40 UTC; L2 observer predictions
  08:14:48 UTC; reveal 08:14:59 UTC; results 08:15:41 UTC. Thus the
  machine-readable prereg in `C4/` predates generation, observer commitment,
  reveal and scoring in this artifact tree. Original root `prereg.json` was
  overwritten by a concurrent worker before relocation; design content was not
  altered. The declared design time (`written_utc` 08:04:59) is the drafting
  time, not the file mtime; exact mtimes are reported here.
- No post-reveal edits to prereg, generator, observer, reveal or evaluator
  scripts after the scored run. `supplemental_ambiguity.py` is explicitly
  post-reveal descriptive extraction; `results.json` remains frozen primary.

## 2. Artifact hashes (key files)

| file | SHA256 |
|---|---|
| `prereg.json` | `8ab46c368de9815d5a9fe089de768729592eb760be4a2e692abb655223b53eac` |
| `PREREGISTRATION.md` | `d6d6db63b85a29ce0daaa9a89e6eed80723ccd28d88fe855fe20f765e57562f6` |
| `generate.py` | `1cb5dbc5023b9ee75fbef7824bccece09d518a0607622acb0987ce9b3119df80` |
| `world.py` | `c52c3acddfed8d72b0b4f742bcfc717a7ddecaed1f48595c054383b2c2e83110` |
| `observer.py` | `1451961b3d0129c9adb98e226bfc489866624d9b974865bce9360275fe944007` |
| `reveal.py` | `367da1d717fb9ebc6efce3a0de743238a3020614c093072bf2d8d5c857fdeaf5` |
| `evaluate.py` | `e73e0dfdb2910966fd2c76b8b2594a9e167a9804c2e383cf575da0425136f6c8` |
| `data/public_manifest.json` | `9d2c0eb6fd9b0d6094cc3ef7d4979e6bc3f434168c24cf62fe5f19978228f39a` |
| `data/hidden_manifest.json` | `63f111ef255ef570900c131cad14ff7735dc6f5e2003c9deeca229a51544f426` |
| `data/predictions/L1/predictions.json` | `a0d12c83b2c1395d12405eb4785ef991ed810697466d2ebaf6612a42d18e3814` |
| `data/predictions/L2/predictions.json` | `3d80bfa0ca054faeff330868d6e3df75624e399370159918ba941e90b6fb2217` |
| `data/predictions/L3/predictions.json` | `8447405ad4356ee9a384c5388f49f98dbe5263db7c1ff8c34bdb392042f3b684` |
| `data/predictions/L1/commitment.json` | `56d02d96380e5ad3e4a222679f717a71231734d8fa9571ee9baf4ed5602cfbb2` |
| `data/predictions/L2/commitment.json` | `d4a852f5fedbe7def1454212bc231ae7e4c49b051375b04b7e801985e53418be` |
| `data/predictions/L3/commitment.json` | `96bc28f3b0772c89327971cf8fcc447d9dbd4640ae85e48e0fcd6ed090af13ca` |
| `data/reveal_log.json` | `eeb32ab982b96b5fd7211bea023c28b3a47ea21a380ac882a9467a4072e58664` |
| `data/results.json` | `8562955ec70c0e9b91e15c804574dc94503e3f991754fd66004a97dafbc95d15` |
| `data/trajectories.json` | `77afeed3a1198f70cf6f3afe65c36662c08bac6849dd44ad0d0b5b3790559981` |
| `data/ambiguity_groups.json` | `b86cfb2d07a8fdc506c619568f60021279b9f9d01e8bc7f785e164132720a582` |
| `data/visualizations/metadata.json` | `6a52ccae8f5fabb70192117836423030d0d45051c60b1181dec0529737ca6fb3` |

## 3. Commands run and exact outputs (selected lines)

1. `python3 -m pytest tests/test_c4.py -q` (final, with generated data)
   -> `9 passed in 0.17s` (earlier pre-generation run: `8 passed, 1 skipped`).
2. `python3 generate.py` (4.1 s)
   -> public train 108, public query 216, public null 432, public files 9,
   hidden files 3; train public label counts: ACTIVE 66, CORE 6, DYN 14,
   FROZEN 6, GEN_INC 54, GEN_UNIFORM 0, PN 20; public_manifest_sha256
   `9d2c0e...28f39a`; hidden_manifest_sha256 `63f111...f426`.
3. Observer runs (public horizon dirs only):
   - L1: 0.53 s; predictions SHA `a0d12c83...e3814`; commitment SHA
     `56d02d96...cfbb2`.
   - L2: 1.01 s; predictions SHA `3d80bfa0...fb2217`; commitment SHA
     `d4a852f5...18be`.
   - L3: 1.64 s; predictions SHA `8447405a...f3b684`; commitment SHA
     `96bc28f3...13ca`.
4. `python3 reveal.py` -> `commitments_verified: 3`; revealed_utc
   `2027-01-01T08:14:59Z`; revealed hashes printed for queries/null/train
   metadata.
5. `python3 evaluate.py` (40.1 s) ->
   `primary_H1_status: fail`, `DYN_query_positives: 23`,
   `DYN_query_negatives: 193`, `DYN_L2_tree_accuracy: 0.8935185185185185`,
   `DYN_L2_tree_balanced_accuracy: 0.5`,
   `DYN_L2_majority_accuracy: 0.8935185185185185`, `H2_supported: false`,
   `H3_supported: true`, `H4_supported: false`, `H5_supported: true`,
   `trajectories_written: 648`, `truth_mismatches_on_recompute: 0`.
6. `python3 evaluate.py --check-vis` -> `visualization_check: PASS`; four SVG
   files verified and raw-file hashes matched.
7. `python3 supplemental_ambiguity.py` (31.8 s) -> L1: 145 groups, 25
   collision groups, 6 any-target opposite groups, max group 12; L2: 162
   groups, 14 collision groups, 0 any-target opposite groups, max group 12;
   L3 same as L2.
8. Public leakage scan (Python reading each public query/null file):
   tokens checked `rule_name, topology, voter, split, biased_voter, noisy_stay,
   cycle, complete, path, star, grid2x3, K33, random_reset, static_identity,
   "truth", "labels"` -> `leak_tokens []` for all 6 files.
9. `git status --porcelain` / `git diff --cached --name-only` -> no staged
   files (see §8; concurrent untracked Program-C files exist outside `C4/`).

## 4. Exact key results (from frozen `data/results.json`)

### Primary H1 (DYN, L=2, 216 queries)

- Truth: 23 positives, 193 negatives; majority label negative (training
  94 neg / 14 pos).
- Tree root is a leaf (no candidate split reduced training misclassification
  below 14/108). Predictions all false. Confusion `TP=0, FP=0, FN=23, TN=193`;
  abstentions 0; accuracy 193/216 = 0.8935185185; balanced accuracy 0.5;
  recall positive 0.0; recall negative 1.0. H1 requires accuracy >= majority +
  0.10 and balanced >= 0.60 -> **FAIL**.

### Hypothesis outcomes

- **H2** (**not supported**): DYN L2 axis accuracies:
  A rule-shift 0.8888888889 (64/72; 8 pos), B topology-shift 0.84375 (81/96;
  15 pos), C both-shift 1.0 (48/48; **0 pos**, vacuous). Preregistered
  `B>=A` and `C<=min(A,B)` false (B<A; C=1).
- **H3** (**supported**): random_reset nulls ACTIVE 216/216, DYN 0/216;
  static_identity nulls DYN 0/216, FROZEN 108/216 = exactly 108 one-active
  initial matches; label-shuffle DYN L2 accuracy mean=min=max 0.8935185185 ==
  majority; observer DYN predictions on nulls: 0 true (0 FP). Resource
  verification: all 432 pairs matched on n, action_count, edges,
  initial_state.
- **H4** (**not supported**): canonical L2: 216 worlds -> 162 groups, 14
  collision groups, max group 12, mean compatible hidden-world set size
  1.333333; opposite-label groups by target: all 0. L1: 145 groups, 25
  collision groups, opposite DYN groups 4 (examples: split vs
  random_structural_a/b at cycle5/allzero and complete n=4,5,6/allzero), any
  target 6. L1>=L2 holds but L2>=1 fails -> not supported; empirically L2
  resolves L1 opposite-DYN collisions.
- **H5** (**supported**): query positives DYN 23, FROZEN 29, PN 52, CORE 29,
  ACTIVE 148, GEN_INC 130, GEN_UNIFORM 14; all target positive sets not equal;
  ACTIVE=true & DYN=false = 125/216; PN true DYN false = 29 (all FROZEN);
  CORE true DYN false = 29. Observer DYN accuracy by horizon:
  L1 0.8935185, L2 0.8935185, L3 0.9166667; L3 balanced 0.8576256 with
  `TP=18, FP=13, FN=5, TN=180` (flipboth 7/7, swap 7/8, split 4/8;
  split FP 9, random_structural_a FP 4). L3 margin over majority is +0.023148
  < +0.10, so H1 would still fail under the preregistered accuracy margin even
  if primary horizon were L3.

### Observer scores L2 (all 7 targets; 216 queries)

`target: acc / balanced / TP,FP,FN,TN / abstain`
- DYN: 0.893519 / 0.500000 / 0,0,23,193 / 0
- PN: 0.861111 / 0.711538 / 22,0,30,164 / 0
- FROZEN: 0.935185 / 0.758621 / 15,0,14,187 / 0
- CORE: 0.935185 / 0.758621 / 15,0,14,187 / 0
- ACTIVE: 1.000000 / 1.000000 / 148,0,0,68 / 0
- GEN_INC: 0.949074 / 0.957692 / 119,0,11,86 / 0 (majority training tie => majority
  abstains, accuracy null)
- GEN_UNIFORM: 0.935185 / 0.500000 / 0,0,14,202 / 0 (0 training positives;
  cannot learn; heldout 14 positives all missed)

L1/L3 scores are in `results.json`; L1 PN/CORE/FROZEN lower than L2; L3 higher
for DYN/PN/FROZEN/CORE/GEN_INC (see README table).

### Null truth and matched-control paired counts

- random_reset (n=216): ACTIVE 216, GEN_INC 216, DYN 0, FROZEN 0, PN 0,
  CORE 0, GEN_UNIFORM 0. Paired query-vs-null truth: DYN `qT_nF=23` rest 0;
  PN `qT_nF=52` rest 0; ACTIVE `qT_nT=148, qF_nT=68` rest 0; FROZEN
  `qT_nF=29` rest 0.
- static_identity (n=216): ACTIVE 108, FROZEN 108, PN 108, CORE 108, DYN 0,
  GEN_INC 0, GEN_UNIFORM 0. Paired query-vs-null: PN
  `qT_nT=38, qT_nF=14, qF_nT=70, qF_nF=94`; FROZEN
  `qT_nT=19, qT_nF=10, qF_nT=89, qF_nF=98`; ACTIVE
  `qT_nT=100, qT_nF=48, qF_nT=8, qF_nF=60`; DYN `qT_nF=23` rest 0.
- Observer on nulls (L2): random_reset DYN/PN/CORE/GEN_UNIFORM accuracy 1.0
  all-negative; ACTIVE 1.0 all-true; static DYN 1.0 all-negative; PN/CORE/
  ACTIVE accuracy 1.0 `TP=108,TN=108`; GEN_UNIFORM 1.0 all-negative. These
  high null accuracies are trivial/definitional for several targets and are
  not evidence of DYN discovery.

### Trajectories / visualization

- `data/trajectories.json`: 648 worlds (216 queries + 432 nulls), every
  reachable terminal SCC retained with exact shortest positive-probability
  witness word, path states, probability, plus labelled 12-step illustrative
  continuation. Recomputed truth vs stored truth mismatches: 0.
- Representative selected by preregistered rule: formation q0192
  (split/star5/allzero; witness distance 4, plotted 16 events, DYN=false,
  FROZEN=true); maintenance q0139 (swap/path5/one_active; witness 0, DYN=true);
  static q0081 (stay/star5/one_active; witness 0, DYN=false, FROZEN=true);
  noisy q0164 (noisy_stay/grid2x3/allzero; witness 0, DYN=false); failure
  q0103 (all0/K33/one_active; witness 1, DYN=false); matched random_reset
  c0384. Selection was not success-filtered; formation picked static-frozen
  split/star5 because that was the fixed prereg tuple.
- SVG accessibility metadata check PASS; 4 figures; raw hashes verified.

## 5. Leakage / role-separation checklist

- Observer read only `data/public/L{L}/{train,queries,nulls}.json`; commitment
  records exact files, byte counts and SHA256; observer script self-contained
  stdlib, no imports of `world.py`/`generate.py`; `hidden_reads=false`.
- Predictions hashes existed and matched commitments before `reveal.py`;
  reveal refused to run without all 3 commitments verified; reveal copies hidden
  truth to `data/revealed/`; `evaluate.py` verifies commitments, public file
  hashes, reveal hashes before scoring.
- Public query/null files contain no rule/topology/edge/truth tokens (leakage
  scan above). Training labels are public by design; training metadata stays
  hidden.
- **Limitation:** same single agent wrote all scripts and ran all roles in one
  session. Functional separation is procedural/directory/hash-enforced, not an
  independent team; results are labelled blinded-procedural. No audit loop.

## 6. Measurement-sensitivity and ambiguity notes

- Horizon: DYN L2 tree constant negative; L3 learns
  `observed_mixed_fraction > 0.984375 AND observed_constant_site_fraction <=
  0.083333` and achieves balanced 0.8576 (18 TP, 13 FP). L1 DYN constant
  negative. PN/FROZEN/CORE/GEN_INC improve with horizon; GEN_UNIFORM stays
  0 recall at all horizons because training support is zero.
- Target definition: ACTIVE and GEN_INC are broad (148 and 130/216 query
  positives); 125/216 ACTIVE worlds are not DYN; random-reset nulls are 216/216
  ACTIVE and GEN_INC but 0 DYN/PN. CORE and FROZEN coincide on this query corpus
  (0 disagreement); PN = DYN union FROZEN (52 = 23 + 29). GEN_UNIFORM (14) is a
  subset of PN.
- Ambiguity: exact canonical grouping (site relabeling + consistent action
  permutation) shows L1 has 4 opposite-DYN groups (split/random-structural
  collisions on cycle5 and complete n=4,5,6 allzero); L2/L3 have 0
  opposite-label groups for all 7 targets, though 14 metadata-collision groups
  remain (max size 12, mean compatible set 1.333). Thus public L2 data identify
  all target labels on this corpus up to canonical equivalence despite
  metadata ambiguity; tree learnability (H1) is a separate question.
- Metric ambiguity: `score_binary` sets balanced_accuracy to the recall of the
  only present class when a subset is single-class (e.g., C_both_shift has 0
  DYN positives -> balanced 1.0, accuracy 1.0 vacuous). This convention is
  recorded as a limitation; raw counts are reported everywhere. GEN_INC
  majority baseline is a 54/54 tie and predicts abstention, so its majority
  accuracy is null.
- H1 design issue: +0.10 accuracy margin over a 89.35% negative majority is very
  stringent; DYN positives 23/216 (10.65%). A balanced-accuracy gate would be
  more discriminative; recorded as design lesson, not post-hoc re-scoring.

## 7. Literature evidence (details in `LITERATURE.md`)

- Aldous & Fill Ch.14 §§14.3–14.4 read online (voter consensus; antivoter
  Prop. 14.19 irreducible non-unanimous class / bipartite alternating
  absorbing). Our pair kernels are related but not identical; exact classes
  computed for our rules.
- Clifford & Sudbury 1973 Biometrika 60(3):581–588 DOI
  10.1093/biomet/60.3.581; Crossref metadata verified, OUP full text 403
  (metadata/abstract only).
- Angluin, Aspnes, Eisenstat, Ruppert arXiv:cs/0608084 metadata/abstract read
  (population protocols; anonymous finite-state pair interactions).
- Yamashita & Kameda IEEE TPDS 7(1):69–89 (1996) PDF read (anonymous networks,
  views/symmetricity).
- Siepe et al. 2024 ADEMP-PreReg DOI 10.1037/met0000695 repository/README read.
- Internal Round-1 Lane A G36 and synthesis SO-R1-02 consulted; no novelty claim.

## 8. Workspace collision note (honest update)

While this run was in progress, another concurrent Program-C worker was writing
unrelated files in the shared parent directory
`.../c_autonomous_discovery/` (`generator.py`, `observer.py`, `evaluator.py`,
`null_models.py`, `c2_blinded_observer_evaluator/`). Our initially written root
`observer.py` and `prereg.json` were overwritten/removed by that concurrent
process. We did not modify or delete the other worker's files. We relocated all
C4 artifacts into the isolated subdirectory
`.../c_autonomous_discovery/c4_blinded_homogeneous/` and rewrote `prereg.json`
(identical design content) and `observer.py` there before running the generator
in that subdirectory (mtimes in §1 confirm prereg -> generation -> observer
commit -> reveal -> evaluation ordering). The parent directory still contains
other workers' untracked files; they are outside this manifest and not part of
this run. `git status --porcelain` shows untracked round2 trees; no files are
staged. This is a residual provenance risk for independent review: the C4 run
itself is self-contained under `C4/`, but the shared parent was not isolated at
the filesystem level.
