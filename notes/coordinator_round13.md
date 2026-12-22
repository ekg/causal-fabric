# Coordinator working notes — Round 13 (reference-free domains, morphisms, closure/chemistry, identifiability)

Goal id: `mxyv6a1e-ppco3y`. Tasks (9): `reference-free-formalism`, `domain-aware-discovery`, `closure-chemistry-iteration`, `closure-theorems-obstructions`, `topological-conservation-laws`, `intrinsic-identifiability-composition`, `computation-scales-cybernetics`, `adversarial-novelty`, `verification-synthesis`.

## Setup (committed on main at `3702433`)

- `ROUND13_BRIEF.md`, `LANE_BOARD_ROUND13.md`.
- `tools/build_claims.py`: 14 Round-13 ledger prefixes (`R13FORM-`, `R13DISC-`, `R13CHEM-`, `R13CTH-`, `R13TOPQ-`, `R13INTID-`, `R13SOURCE-`, `R13LEAN-`, `R13BENCH-`, `R13DSIM-`, `R13CYB-`, `R13UNIF-`, `R13ADV-`, `R13SPECADV-`).
- `tools/verify_manifests.py`: `verify_round13` (`round13_hashes`).
- Round-12 brief/lane board/tools scaffolding (commits `9e2767d`, `8735189`) preserved on main; partial Round-12 worktree branches (closure-model `1e4b467`, bench `f1121e0`) not merged; old Round-12 workers interrupted when the new goal superseded them.

## Key Round-13 conventions / phenomena

- Rule-110 ether `w=00010011011111` (`p=14`, raw `s=10`, signed `s=-4`, `L=7`); ring 1120, interval `[281,302)` replaced by ether shifted by 6: interfaces move at `-1/2` (left) and `2/3` (right); cells differing from original ether = `11,67,123,179,235,291` at `t=0,84,168,252,336,420`; phase-displacement charges `6` and `8` sum to `0 mod 14`.
- Objects = vacuum phases/domains; particles = morphisms `A --p--> B`; interactions = rewrites on composable morphisms; charge `Q(p)=φ_right−φ_left (mod p)`.
- Reference-biased defect `D_t=X_t⊕B_t` can grow extensively for a domain wall (reference bias); reference-free descriptions use phase segmentation + interfaces/morphisms.
- Closure iteration `P_{n+1}=P_n ∪ ⋃_{a,b∈P_n} Products(a,b)`; distinguish elementary vs composite species and generating grammar vs molecule count; modalities finite closure / finite-grammar combinatorial chemistry / hierarchical organization / breakdown / self-constructing.
- Always report raw vs signed shift and lab vs ether-frame velocities; exact arithmetic; caps explicit; labels proved/independently reproduced/numerically supported/conjectural/refuted.

## Stages

- **Stage A (9 concurrent, dispatched):** `refdom-formalism`, `refdom-discovery`, `closure-chemistry`, `closure-theory`, `topo-charges`, `intrinsic-identifiability`, `lean-refdom`, `source-audit`, `bench`. Prompts `/tmp/round13_prompts/`.
- **Stage B (3, after Stage-A merge):** `domain-simulator`, `cybernetics-chemistry`, `unified`.
- **Stage C (2 adversarial, after Stage-B merge):** `closure-adv`, `spec-adv`.

## Integration checklist

- Merge lane branches; run all Round-13 lane tests + `verify_manifests.py` + `build_claims.py`.
- Add `Round13` Lake target to `proofs/lean/lakefile.toml`; verify `lake build` and no `sorryAx`.
- Extend `tools/reproduce.sh --full` with Round-13 Stage A/B/C waves.
- Reconcile gauges/charge conventions/canonical IDs; fix adversarial discrepancies; refresh manifests.
- Update `GOAL_SPEC.md` (G8), `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `REFINEMENT.md`, `STATUS.md`, `README.md`, `notes/coordinator_round13.md`; write `report_round13.md` with strongest answer, worked example, deepest counterexample/obstruction, exact assumptions, open map, next decisive experiment.
- Run `bash tools/reproduce.sh --quick` (0 failures), push `origin/main`, verify clean, complete 9 goal tasks with evidence and complete goal.

## Final Round-13 integration

All 14 lanes completed and merged onto `main` in three waves (Stage A 9, Stage B 3, Stage C adversarial 2). Integration actions: merged all branches; added `Round13` Lake target (41 jobs; 35 theorems); `tools/build_claims.py` carries 14 Round-13 ledger prefixes (2456 integrated claims; 232 Round-13: 179 proved, 18 independently reproduced, 21 conjectural, 14 refuted); `tools/verify_manifests.py` verifies 12 Round-13 manifests / 118 Round-13 hashes; `tools/reproduce.sh --full` includes Round-13 Stage A/B/C waves; repaired stale domain-sim notes hash (b49344…→74c02240…) with manifest refreshed; preserved all adversarial qualifications and convention witnesses; wrote `report_round13.md`; updated `GOAL_SPEC.md` (G8), `ASSUMPTIONS.md` (G1–G8), `COUNTEREXAMPLES.md`, `REFINEMENT.md` (R16–R17), `STATUS.md`, `README.md`.

Selected frontier: reference-free vacuum-phase/domain-morphism formalism with exact Rule-110 ring-1120 `[281,302)` shifted-6 witness (defect counts 11,67,123,179,235,291 at t=0..420; interfaces -1/2, 2/3; charges 6+8=0 mod 14), reclassification of all 210 Round-11 unresolved entries (0 bare shifted domains, 90 single shifted-domain+particle-pair, 42 bounded multi-domain, 77 larger multi-domain, 1 other; all exact piecewise-phase chains total charge 0 mod 14), reference-free discovery + compressed admissible graph (471,520 raw bits vs 84 static graph bits), closure/chemistry (Rule-110 3 rounds 13→11→1 new species; 1757-experiment network; 21-species autocatalytic core; panel classes vacuous 7/ballistic 3/weak 1/open 1; general finite-closure/hierarchy/mass/duplication theorems), topological charge endpoint/gauge theorems + Rule-184 microscopic bridge (Rule-54 Z4 torsion; Rule-110 no bridge in caps; Sausedo-Solorio abstract-only), intrinsic identifiability/composition limits (Rule-184 N=8 `101` ambiguity; template indistinguishability), domain-aware event-driven simulator with reproduction theorem and sustained `T=10^5` certificates (seven-domain ring `X_{t+4}=shift_{-2} X_t`; collision onset t=905; 112,000,000 hypothetical cell-steps vs interface operations), cybernetics/chemistry reach assessment, Lean `Round13` 35 theorems, bench, source audit (52 new entries; 11 direct; partially novel at most), adversarial `closure-adv` (317 field checks 0 failures) and `spec-adv` (295 checks 0 violations, 27 hygiene items, 130 convention declarations).

Final verification: `bash tools/reproduce.sh --quick` — 0 failures (parallel pytest exact count in report/final commit, Lake 41 jobs, 118 Round-13 hashes + prior manifests).
