# Coordinator working notes — Round 10 (CA spacetime primitives → QCA, quantum theory, special relativity)

Goal id: `mxymxm54-gtdrei`. Active goal tasks: `qca-primitives-model`, `sr-discrete-kinematics`, `sr-continuum-recovery`, `qca-dirac-weyl`, `qm-amplitudes-born`, `adversarial-novelty`, `verification-synthesis`.

## Wave state (working)

Round-10 brief and lane board committed on `main` at `9ba5ef1` (`ROUND10_BRIEF.md`, `LANE_BOARD_ROUND10.md`); `tools/build_claims.py` carries Round-10 ledger prefixes (`R10QCA-`, `R10NOSIG-`, `R10SRBOOST-`, `R10SRCONT-`, `R10DIRAC-`, `R10DOUB-`, `R10BORN-`, `R10STAB-`, `R10ENTGEO-`, `R10RELOBJ-`, `R10SOURCE-`, `R10LEAN-`, `R10BENCH-`, `R10SRADV-`, `R10QMADV-`, `R10SPECADV-`); `tools/verify_manifests.py` has `verify_round10` (`round10_hashes`).

Wave 1 `subagent` swarm dispatched (13 concurrent workers, isolated git worktrees from `9ba5ef1`, model `lunaroute/deepseek-4.1-flash-1214`, reasoning high/max):
`qca-model`, `qca-nosignal`, `sr-discrete-boost`, `sr-continuum-limit`, `qca-dirac`, `qca-doubling`, `qm-hilbert-born`, `qm-stabilizer-clifford`, `qca-entanglement-geometry`, `relativistic-objects`, `lean-qca`, `source-audit`, `qca-bench`.
Prompt files: `/tmp/round10_prompts/<lane>.md` (shared discipline in `common.md`).

Wave 2 (to dispatch after wave-1 merge): `sr-adv`, `qm-adv`, `qca-spec-adv`.

## Key conventions to reconcile at integration

- QCA declaration fields: `H_site=C^d`, lattice/boundary, one-step unitary radius or finite-depth circuit, Fourier symbol `U(k)` with eigenvalues `exp(-i omega(k) tau)`, lattice spacing `a`, time step `tau`, `c=a/tau`, scaling schedule `a,tau→0`, momentum scale, branch/band, arithmetic field.
- Exact fields in use: `Q`, `Q(i)`, cyclotomic, formal rational series; numerical eigenvalues/SVD only supporting with declared tolerance.
- Null-coordinate conventions may differ across `sr-discrete-boost`, `sr-continuum-limit`, `qca-dirac`, `relativistic-objects`; reconcile at integration via `qca-spec-adv` and explicit unit/sign table.
- `qm-hilbert-born` must separate axioms (Hilbert/tensor/Born/measurement) from derived consequences; no "Born derived" overclaim.
- `qca-nosignal` light-cone support theorem is the discrete causal-speed foundation; cite from `relativistic-objects` (no superluminal signal claim) and continuum limit.
- `sr-continuum-limit` exact obstruction: finite-range symbol Laurent polynomial in `z=e^{ika}` ⇒ analytic/periodic in `k`; exact Lorentz dispersion (massless `|k|` non-analytic at 0) impossible for nontrivial finite-range QCA.
- `qca-doubling` must track Nielsen–Ninomiya hypotheses exactly; avoid universal no-go claims beyond declared scope.

## Required upcoming integration

- Merge selected lane branches; inspect notes/claims/tests/manifests; reconcile conventions into canonical `report_round10.md`.
- Ensure central continuum-recovery/Dirac/no-signaling results are proved or explicitly obstructed/refuted under named hypotheses; independent replication via `sr-adv`, `qm-adv`; spec/axiom audit via `qca-spec-adv`.
- Lean `Round10` target added to `proofs/lean/lakefile.toml` at integration; verify no `sorryAx`.
- `tools/reproduce.sh --full` includes Round-10 lane reruns; quick stays `tools/run_tests_parallel.py`.
- Update `GOAL_SPEC.md` (G5), `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `REFINEMENT.md`, `STATUS.md`, `README.md`, `notes/coordinator_round10.md`; `claims.tsv` via `tools/build_claims.py`; `report_round10.md`; push `origin/main`; mark goal tasks with evidence and complete goal.

## Final Round-10 integration

All 16 lanes completed and merged onto `main` (13 wave-1 + 3 wave-2): `qca-model`, `qca-nosignal`, `sr-discrete-boost`, `sr-continuum-limit`, `qca-dirac`, `qca-doubling`, `qm-hilbert-born`, `qm-stabilizer-clifford`, `qca-entanglement-geometry`, `relativistic-objects`, `lean-qca`, `source-audit`, `qca-bench`, `sr-adv`, `qm-adv`, `qca-spec-adv`.

Integration actions: merged 16 lane branches; added `Round10` Lake target (`proofs/lean/lakefile.toml`, 37 build jobs, 35 theorems); `tools/build_claims.py` carries 16 Round-10 ledger prefixes (2016 integrated claims, 266 Round-10); `tools/verify_manifests.py` verifies 14 Round-10 manifests / 116 Round-10 hashes; `tools/reproduce.sh --full` includes Round-10 producer + wave-2 batches; repaired four target-lane discrepancies and one spec-adv counterexample (`sr-discrete-boost` strict `>` label; `sr-continuum-limit` §7.2 proof step and `x=pi` central-difference value; `qca-nosignal` explicit disjoint-layer hypothesis; `qca-dirac` repaired Theorem 3 proof constant `3/8`; `relativistic-objects` `D+2` guard order in scaling series) with refreshed manifests; wrote `report_round10.md`; updated `GOAL_SPEC.md` (G5), `ASSUMPTIONS.md` (F1–F8), `COUNTEREXAMPLES.md`, `REFINEMENT.md` (R12–R13), `STATUS.md`, `README.md`.

Selected frontier: exact finite-dimensional unitary QCA bridge + proved light-cone/causal-order/no-signaling + rational boost group law/integral lattice Lorentz obstruction + explicit-remainder continuum Lorentz/Poincaré recovery (`C6=761580037/8847360`, `|v_g|≤c`) + exact finite-range obstructions + explicit 1+1D Dirac/2+1D Weyl/3+1D Dirac QCA constructions + doubling analysis + finite Hilbert/Born (axioms vs derived; dim-2 non-uniqueness) + GF(2)/Clifford bridge + area-law/entanglement bounds + relativistic wavepacket/velocity-addition obstructions; independent replication `sr-adv` (99040 checks, 79/83 fields, 4 discrepancies repaired/qualified), `qm-adv` (6679 checks, 30/33 replicated, 3 qualified, 0 refuted), `qca-spec-adv` (20-entry ledger: 1 counterexample repaired, 19 qualifications); source novelty `partially novel` at most (96 new sources, 78 direct).

Final verification: `bash tools/reproduce.sh --quick` — 0 failures (parallel pytest 1588 tests / 132 files, Lake 37 jobs, 116 Round-10 hashes + prior manifests).
