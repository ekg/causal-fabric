# Wave-9 Orchestration Log

*Actual parallel dispatch record for `notes/computation_as_spacetime/wave9/WAVE9_BRIEF.md`. Audit metadata, not a research result. Baseline `HEAD` at dispatch: Wave-8 commit `d0b661d0`. No commit was made in Wave 9; the log is updated retrospectively during the Wave-9 status/manuscript-integration pass (Dispatch 5).*

## Dispatch 1 — joint construction / ULRF / geometry / CTX-CNS / min-base batch (5 concurrent lanes)

- Workflow id: `d648f653-a8ac-4a03-bcd3-cc763b4a37bc`
- Mission id: `5d97a5f2-9beb-4f3a-8a7c-e8943b4ff288`
- Launched labels: `W9-A-joint-construction`, `W9-B-ULRF-positive-table`, `W9-C-intrinsic-geometry`, `W9-D-common-ctxt-alle`, `W9-E-minimum-base-general`.
- **Actual outcome (recorded after artifacts existed):**
  - **W9-A** (`W9-A-joint-construction`) — **completed**: `notes/computation_as_spacetime/wave9/W9-A_joint_construction.md`; lab `experiments/computation_as_spacetime/wave9/W9_A_joint_construction/`. Audit fixes E7/E8/G3/G6 applied later.
  - **W9-B** (`W9-B-ULRF-positive-table`) — **completed**: `notes/computation_as_spacetime/wave9/W9-B_ulrf_positive_or_boundary.md`; lab `experiments/computation_as_spacetime/wave9/W9_B_ulrf/` (`tables/E2_ulrf.json`, `tables/VASS_example.json`). Takes the strengthened-boundary disjunct; positive table remains open. Audit fixes G1/G2 applied later.
  - **W9-C** (`W9-C-intrinsic-geometry`) — **original run failed**; replaced by a fast W9-C run (`C_fast`) which **completed**: `notes/computation_as_spacetime/wave9/W9-C_intrinsic_geometry.md`; lab `experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/`. `C_orig` produced no delivered note/lab and is not cited. Audit fixes E1/E4/E5/G5 applied later.
  - **W9-D** (`W9-D-common-ctxt-alle`) — **completed**: `notes/computation_as_spacetime/wave9/W9-D_common_ctxt_cns_or_alt_e.md`; lab `experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/`. ALT-E absent. Audit fixes E2/G4 applied later.
  - **W9-E** (`W9-E-minimum-base-general`) — **attempted / absent / incomplete**: **no `W9-E` note and no `W9_E_*` lab directory or other W9-E artifact exists**; no W9-E result may be cited. The W8-E prior and its open items stand (recorded in `SYNTHESIS_WAVE9.md` §1.10/§6.17 and `W9_AUDIT_FIXES.md` §5).

## Dispatch 2 — premium-coding / dynamical / blinded / Lean / alternative batch (5 concurrent lanes)

- Workflow id: `68507153-31a6-466d-9c69-d849766b67e0`
- Mission id: `079d13e7-a6e6-47a5-8b7f-c798ee0598de`
- Launched labels: `W9-F-premium-coding`, `W9-G-dynamical-coupling`, `W9-H-blinded-round4`, `W9-I-lean-wave8`, `W9-J-fresh-alternative`.
- **Actual outcome (recorded after artifacts existed):** all five lanes **completed**:
  - **W9-F** — `notes/computation_as_spacetime/wave9/W9-F_premium_coding.md`; lab `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/` (minor diameter fix applied later).
  - **W9-G** — `notes/computation_as_spacetime/wave9/W9-G_dynamical_coupling.md`; lab `experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/` (audit fix E6 applied later).
  - **W9-H** — `notes/computation_as_spacetime/wave9/W9-H_blinded_round4.md`; lab `experiments/computation_as_spacetime/wave9/W9_H_blinded_round4/` with frozen `PREREGISTRATION.md`, frozen calibration, frozen-before-evaluation `independent_verify.py`, and official `run_eval/` (68/71 checks, 3 preserved honest misses; official `run_eval` untouched by later passes).
  - **W9-I** — `notes/computation_as_spacetime/wave9/W9-I_lean_wave8.md`; new `proofs/lean/CausalFabric/Wave9Formal.lean` plus authorized updates to `proofs/lean/CausalFabric/{Integration.lean,README.md,CORRESPONDENCE.md}` (codex agent). Full verifier PASS recorded: 23 modules / 2146 audited constants / 1251 theorem constants / 984 probes / 0 violations.
  - **W9-J** — `notes/computation_as_spacetime/wave9/W9-J_fresh_alternative.md`; lab `experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative/` (stale census text fixed later under E3).

## Dispatch 3 — W9-K fresh synthesis + adversarial review + independent verification (3 concurrent lanes)

- Workflow id: `b43a…` (prefix as recorded by the orchestrator; full identifier not present in the working tree at integration time).
- **Actual outcome:** all three lanes **completed**:
  - **W9-K** — `notes/computation_as_spacetime/wave9/SYNTHESIS_WAVE9.md` (fresh independent synthesis of Waves 1–9; appeared concurrently during the verification run, mtime 2027-01-02 08:35:59 UTC).
  - **Adversarial review** — `notes/computation_as_spacetime/wave9/ADVERSARIAL_REVIEW_WAVE9.md` (findings E1–E8, G1–G7, minor W9-F, W9-E absence, W9-K not yet present at its review time).
  - **Independent verification** — `notes/computation_as_spacetime/wave9/VERIFICATION_WAVE9.md` (PASS with recorded gaps; historical pre-fix record preserved unedited; dated post-audit addendum appended by Dispatch 5).

## Dispatch 4 — adversarial audit fixes (1 worker)

- Workflow id: `c2a…` (prefix as recorded by the orchestrator; full identifier not present in the working tree at integration time).
- Run id: `e2e0974e…` (prefix as recorded).
- **Actual outcome:** **completed** — `notes/computation_as_spacetime/wave9/W9_AUDIT_FIXES.md`; corrections E1–E8/G1–G7 applied to the affected lane notes and regression tests (W9-C tests 7→8, W9-D 17→18, W9-G 8→9; W9-J stale census numbers corrected; results hashes unchanged; W9-H official `run_eval` untouched; W9-I Lean sources unchanged; W9-E recorded absent; no prior-wave/manuscript edit; no commit).

## Dispatch 5 — Wave-9 status/manuscript integration and Draft 0.9 (1 worker; completed)

- Workflow id: `397f8112-1306-4f1a-af61-be7346ef374f`; run `c121a77c-9a42-4f4e-84d0-f05787e66ffc` (`research-worker`, completed).
- **Actual outcome:** completed. Created `notes/computation_as_spacetime/wave9/STATUS_WAVE9.md`; updated `manuscript_causal_fabric.md` to Draft 0.9 with §18 Wave-9 consolidation and change-log row 0.9 (preserving §§1–17); updated this `ORCHESTRATION_LOG.md`; appended the dated post-audit addendum to `VERIFICATION_WAVE9.md`; read back results hashes. Final post-synthesis verification passed (`FINAL_VERIFICATION_WAVE9.md`); Wave-9 integration is committed.

## Dispatch 6 — final post-synthesis verification (1 worker; completed)

- Workflow id: `b7dadf2c-2b85-48b5-af00-d1be9ef23e7f`; mission id `1ca41709-8acb-4479-9da2-96802d51c61e`; run `8468282a-68fa-422c-b47e-4ea48c4e1986` (`research-worker`, completed).
- Artifact: `FINAL_VERIFICATION_WAVE9.md`; all executable/Lean/hash/hygiene/live-claim gates passed; W9-E absent; official W9-H `run_eval` untouched.

## W9-E record (attempted / absent / incomplete)

`W9-E` (`W9-E-minimum-base-general`, dispatched in Dispatch 1) was attempted but not delivered. There is **no `W9-E` note, no `W9_E_*` lab directory, and no W9-E artifact** in `notes/computation_as_spacetime/wave9/` or `experiments/computation_as_spacetime/wave9/` (directory listings confirm absence). No Wave-9 minimum-base result exists and none may be cited. The prior remains W8-E: prefix-antichain lemma; strong proper ⇔ multiset proper; labelled/unlabelled weak proper ⇔ history-surjective; M-exact strictly stronger (`P_sep`/`P_split`/`P_double` separate); rooted source + M-exact ⇒ singleton fibres/isomorphism; graph-PES ↔ triangle-free connected covering dictionary and divisor criteria; infinite non-unique least-base family `P_k=S_k(W_prime)` with `|V|=18·2^k−2` and two non-isomorphic least proper-prime ACF bases of size `9·2^k−1` for every `k≥0` (bridgeless vs `2^k` bridges), join not an ACF; bounded `n≤6` census 0 non-unique. General finite-PES least-cardinality classification, M-exactness/strong-properness classification, flow/asymmetric carriers, observer resources, base lattice, W7's incomplete `n=4` search and the bounded `n≤6` census remain `[O]`.

## Concurrency / worker-run counts

Attempted worker runs across Dispatches 1–6: **19 launched = 15 delivered + 4 non-delivering attempts** (including replacements and one duplicate audit-fix attempt):

- **Delivered (15):** W9-A, W9-B, W9-C_fast, W9-D, W9-F, W9-G, W9-H, W9-I, W9-J, W9-K synthesis, adversarial review, independent verification, audit-fix pass, Dispatch 5 manuscript integration, Dispatch 6 final verification.
- **Non-delivering (4):** W9-C original run (failed; replaced by C_fast), W9-E original run and W9-E fast replacement (both failed; no artifacts), and a duplicate audit-fix attempt interrupted before delivery.

Ten delegated fresh worker lanes were launched concurrently across the first two detached workflows (five + five), including one codex agent for W9-I Lean; Dispatch 3 added three concurrent lanes; Dispatch 4 applied audit fixes; Dispatch 5 performed manuscript integration; Dispatch 6 performed final verification. Workers wrote only new Wave-9 notes/labs (or assigned Lean module/integration updates); no prior-wave research edits were made; no commit was made.

## Integration status (updated in Dispatch 5)

- [x] Dispatch 1 completion and review — delivered lanes A, B, C (replacement), D; **W9-E attempted/absent** (no artifacts); audit fixes applied in Dispatch 4
- [x] Dispatch 2 completion and review — F, G, H, I, J delivered; audit fixes/minor correction applied in Dispatch 4
- [x] W9-K independent synthesis — `SYNTHESIS_WAVE9.md`
- [x] Adversarial/verification pass — `ADVERSARIAL_REVIEW_WAVE9.md`, `VERIFICATION_WAVE9.md` (pre-fix record preserved; dated post-audit addendum appended)
- [x] Audit fixes — `W9_AUDIT_FIXES.md`; corrections E1–E8/G1–G7 and W9-F minor diameter applied; results hashes unchanged; W9-E recorded absent
- [x] Manuscript Draft 0.9 and status ledger — `manuscript_causal_fabric.md` Draft 0.9 (§18, change-log row 0.9), `STATUS_WAVE9.md`, this log, and the `VERIFICATION_WAVE9.md` addendum
- [x] Final post-synthesis verification — **PASS with recorded gaps/drift; see `FINAL_VERIFICATION_WAVE9.md`** (2027-01-02; hygiene clean, all lanes/hashes/Lean gate reproduced, W9-E absent; no blockers)
- [x] Commit — Wave-9 integration committed after final verification (see git log)

*Status entries are appended only after actual artifacts and checks exist. Final post-synthesis verification passed with recorded gaps (`FINAL_VERIFICATION_WAVE9.md`); Wave-9 integration is committed; the overall program is not completed.*
