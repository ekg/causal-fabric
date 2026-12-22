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
