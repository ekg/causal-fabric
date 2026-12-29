# Stage 6 Status

Status: complete Stage-6 implementation; `check_stage6.py --json` PASS from repository root and `/tmp` with Stage-1–5 checkers green; Stage-6 pytest contract passed; independent verifier PASS with 218/218 distinct tamper probes rejected; `Stage6AlgebraicGeneral.lean` compiles rc0 standard axioms only.

- Library: 256 masks, restoring all `[0,1,2,4,64,128]`, 250 failure certificates; 32 total conditions = 15 theorem / 16 counterexample / 1 open (rule-library subset 8 = 4 theorem / 3 counterexample / 1 open); k=5 counterexample for self_and_parity.
- Stochastic/quantitative: 50,625 kernels, 5 support-invariant properties 0 failures, role diff 636 (735 vs99); 303,750 exact hitting values, mass conservation true, threshold separation counts; candidate condition formula/exact rational witnesses.
- Async: 130,432 systems, 18 points, failure counts 120/120/75/120/93/93, 6 restrictions all counterexample; full subset support closure theorem; round-robin fairness separation witness; relation 50,625 counts 2025/6525/14400/43200/4864/735; resolved async relation characterization; Stage-5 labels canonicalized (preserved counts/witnesses).
- Adaptive: exact decision frontiers B1=6/B2=47, adaptive dominates sequential, gap0, Bayes min budget19; 40 cases up to n=12, 20/20 patterns, 5 policies zero in-class wrong, partial hide/reveal, multi-gate; selected adaptive5 passive runs machine-checked in Lean.
- Lean/verifier: `Stage6AlgebraicGeneral.lean` 12 printed theorem axiom checks standard; verifier 218 tamper probes; cwd-independent; root claims/prior manifests preserved; 3 SVGs; discoveries note `.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-6.md`.
