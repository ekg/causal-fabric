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
