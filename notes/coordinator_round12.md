# Coordinator working notes — Round 12 (iterated closure of the emergent particle ontology)

Goal id: `mxyur03v-2jhokw`. Tasks (8): `closure-formalism`, `rule110-closure-iterations`, `panel-closure-classification`, `sustained-interacting-long-horizon`, `conservation-microscopic-bridge`, `cybernetic-closure-criterion`, `adversarial-novelty`, `verification-synthesis`.

## Setup (committed on main at `9e2767d`)

- `ROUND12_BRIEF.md`, `LANE_BOARD_ROUND12.md`.
- `tools/build_claims.py`: 12 Round-12 ledger prefixes (`R12CLOS-`, `R12R110-`, `R12PANEL-`, `R12SUS-`, `R12BRIDGE-`, `R12CYB-`, `R12HIER-`, `R12SOURCE-`, `R12LEAN-`, `R12BENCH-`, `R12ADV-`, `R12SPECADV-`).
- `tools/verify_manifests.py`: `verify_round12` (`round12_hashes`).

## Canonical conventions

ECA `f_R(l,c,h)=(R>>(4*l+2*c+h))&1`; ring `shift_s(w)[i]=w[(i-s) mod p]`; background `F_R(w)=shift_s(w)`, `L=p/gcd(p,s)`; Rule-110 ether `00010011011111` p=14 raw s=10 signed s=-4 L=7; defects relative to declared background phase; lab velocity `d/q` and ether-frame residues `(d-sq) mod p` / raw `(d-sq)/q` reported separately; exact interface/transducer + Round-9 sensor/actuator/memory/environment; caps explicit; exact arithmetic; labels proved/independently reproduced/numerically supported/conjectural/refuted. Round-11 cross-lane species-ID mismatch must be reconciled by canonical IDs (catalog S01 = collision R110-S05; q=4 R110-S01 absent from catalog).

## Stages

- **Stage A (6 concurrent, dispatched):** `closure-model`, `rule110-closure`, `panel-closure`, `lean-closure`, `source-audit`, `bench`. Prompt files `/tmp/round12_prompts/`.
- **Stage B (4, after Stage-A merge):** `sustained-long-horizon`, `conservation-bridge`, `cybernetic-criterion`, `hierarchy-growth`.
- **Stage C (2 adversarial, after Stage-B merge):** `closure-adv`, `spec-adv`.

## Integration checklist

- Merge lane branches; run all Round-12 lane tests + `tools/verify_manifests.py` + `tools/build_claims.py`.
- Add `Round12` Lake target to `proofs/lean/lakefile.toml`; verify `lake build` and no `sorryAx`.
- Extend `tools/reproduce.sh --full` with Round-12 Stage A/B/C waves.
- Reconcile conventions/canonical IDs; fix adversarial discrepancies; refresh manifests.
- Update `GOAL_SPEC.md` (G7), `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `REFINEMENT.md`, `STATUS.md`, `README.md`, `notes/coordinator_round12.md`; write `report_round12.md` with strongest answer, worked example, deepest counterexample/obstruction, exact assumptions, open map, next decisive experiment.
- Run `bash tools/reproduce.sh --quick` (0 failures), push `origin/main`, verify clean status, complete 8 goal tasks with evidence and complete goal.

## Resumed Round-12 execution (after Round-13 completion and goal restoration)

The Round-12 goal `mxyur03v-2jhokw` was restored active after Round 13 (`mxyv6a1e-ppco3y`) completed and was approved. Round-13 results (on main at `cca3b7d`) are available as prior data; the two partial Round-12 Stage-A branches were merged at `17c9a4f`:
- `experiments/round12_closure_model/` (commit `1e4b467`): species canonicalization/equivalence/IDs, language state `L`, update operator `Phi`, closure modalities, Round-11 ID reconciliation (catalogue S01 = collision R110-S05; q=4,e=-2 and q=30,e=-8 absent from catalogue).
- `experiments/round12_bench/` (commit `f1121e0`): deterministic closure benchmark over panel [110,54,184,30,45,22,90,0,255].
Both test suites pass (22 tests); `round12_hashes=19`; claims rebuilt.

Stage A dispatched (8 concurrent workers, prompts `/tmp/round12_prompts/`): `rule110-closure`, `panel-closure`, `sustained-long-horizon`, `conservation-bridge`, `cybernetic-criterion`, `hierarchy-growth`, `lean-closure`, `source-audit`.

Stage B (to dispatch after Stage-A merge): `closure-adv`, `spec-adv`.

Integration checklist: merge lanes; verify manifests and claims; add `Round12` Lake target (41+ jobs, lean-closure); extend `tools/reproduce.sh --full` with Round-12 waves; write `report_round12.md`; update `GOAL_SPEC.md` G7, `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `REFINEMENT.md`, `STATUS.md`, `README.md`, `notes/coordinator_round12.md`; run `bash tools/reproduce.sh --quick` (0 failures); push `origin/main`; complete the 8 Round-12 tasks with evidence and complete the goal.
