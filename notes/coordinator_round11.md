# Coordinator working notes — Round 11 (automatic particle physics from classical CA rules)

Goal id: `mxyrp0b8-bk4d2n`. Tasks (8): `vacuum-object-discovery`, `particle-kinematics-interactions`, `conserved-laws`, `emergent-simulator-theorem`, `rule110-long-horizon`, `intrinsic-boundaries-identifiability`, `adversarial-novelty`, `verification-synthesis`.

## Setup (committed on main at `b8673fa`)

- `ROUND11_BRIEF.md`, `LANE_BOARD_ROUND11.md`.
- `tools/build_claims.py`: 14 Round-11 ledger prefixes (`R11VAC-`, `R11OBJDISC-`, `R11R110CAT-`, `R11COLL-`, `R11CONS-`, `R11SIM-`, `R11LONG-`, `R11INTB-`, `R11SOURCE-`, `R11LEAN-`, `R11BENCH-`, `R11ADV-`, `R11SIADV-`, `R11SPECADV-`).
- `tools/verify_manifests.py`: `verify_round11` (`round11_hashes`).

## Canonical conventions

ECA `f_R(l,c,h)=(R>>(4*l+2*c+h))&1`; ring `shift_s(w)[i]=w[(i-s) mod p]`; background `F_R(w)=shift_s(w)`, temporal period `L=p/gcd(p,s)`; Rule-110 ether `00010011011111` p=14 s=10 L=7; defects relative to declared background phase; moving window `W_t=[a+vt, a+vt+w-1]`; always report lab velocity and ether-frame residue `d-sq mod p`; exact causal interface (backward cone minus window) + Moore/Mealy minimal quotient; sensors/actuators/memory/environment per Round-9; caps explicit; exact arithmetic; labels proved/independently reproduced/numerically supported/conjectural/refuted.

## Stages

- **Stage A (8 concurrent, dispatched):** `vacuum-discovery`, `object-discovery-general`, `rule110-catalog`, `collision-catalog`, `intrinsic-boundaries`, `lean-particles`, `source-audit`, `bench`. Prompt files `/tmp/round11_prompts/`.
- **Stage B (3, after Stage-A merge):** `conservation-laws`, `emergent-simulator`, `rule110-long-horizon`.
- **Stage C (3 adversarial, after Stage-B merge):** `rule110-adv`, `sim-intrinsic-adv`, `spec-adv`.

## Integration checklist (when lanes land)

- Merge lane branches; run all Round-11 lane tests + `tools/verify_manifests.py` + `tools/build_claims.py`.
- Add `Round11` Lake target to `proofs/lean/lakefile.toml`; verify `lake build` and no `sorryAx`.
- Extend `tools/reproduce.sh --full` with Round-11 lanes (Stage A→B→C waves).
- Reconcile conventions (ether shift sign/lab vs ether-frame velocities; window/interface definitions; caps) via `spec-adv` and explicit table in `report_round11.md`.
- Fix any lane discrepancies/counterexamples found by adversarial lanes; refresh manifests.
- Update `GOAL_SPEC.md` (G6), `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `REFINEMENT.md`, `STATUS.md`, `README.md`, `notes/coordinator_round11.md`; write `report_round11.md` with strongest answer, worked example, deepest counterexample/obstruction, exact assumptions, open map, next decisive experiment.
- Run `bash tools/reproduce.sh --quick` (0 failures), push `origin/main`, verify clean status, complete goal tasks with evidence and goal.

## Final Round-11 integration

All 14 lanes completed and merged onto `main` in three waves (Stage A: 8; Stage B: 3; Stage C adversarial: 3). Integration actions: merged all branches; added `Round11` Lake target (41 jobs; 35 theorems); `tools/build_claims.py` carries 14 Round-11 ledger prefixes (2224 integrated claims; 208 Round-11); `tools/verify_manifests.py` verifies 12 Round-11 manifests / 112 Round-11 hashes; `tools/reproduce.sh --full` includes Round-11 Stage A/B/C waves; repaired documentation discrepancies from adversarial audit (conserved control count three→four; intrinsic past-word `01000`→`00010`, anchor-gauge qualifiers, W2/C3-skip errata) with manifests refreshed; preserved A3 catalogue schema/velocity-frame caveats and all adversarial qualifications; wrote `report_round11.md`; updated `GOAL_SPEC.md` (G6), `ASSUMPTIONS.md` (G1–G8), `COUNTEREXAMPLES.md`, `REFINEMENT.md` (R14–R15), `STATUS.md`, `README.md`.

Selected frontier: exactly certified rule-only pipeline (backgrounds → objects/interfaces → species catalogue → collision tables → table-relative conservation laws → event-driven simulator with reproduction theorem → decisive Rule-110 prediction to `T=100,000` on a 2240-cell ether ring: 3 certified annihilations at t=72,181,288, 501/501 direct rows through T_verify=500, recurrent tail `X_{t+3}=shift_2(X_t)` + induction; 224M hypothetical cell-steps vs 3 events/26 pair scans/171 patches); intrinsic-boundary criteria C1/C2/C3 with phase/objective/readout/background gauge and identifiability limits; Lean `Round11` (35 theorems); bench (9-rule panel, 204 species, 147 transducers, 1402+ checks); adversarial `rule110-adv` (11,250 field checks, 0 mismatches; 10 replicated/2 qualified/0 refuted), `sim-intrinsic-adv` (9 tests; numeric targets replicate; doc discrepancies repaired), `spec-adv` (36-entry ledger: 12 consistent, 24 needs_qualification, 0 counterexample_found); source audit 67 new entries (33 direct), novelty `partially novel at most`.

Final verification: `bash tools/reproduce.sh --quick` — 0 failures (parallel pytest 1740 tests / 145 files, Lake 41 jobs, 112 Round-11 hashes + prior manifests).
