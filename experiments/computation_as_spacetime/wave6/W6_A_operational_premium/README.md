# W6-A — Operational factorization premium at large R

Wave-6 exact lab (Computation as Spacetime). Stdlib only, deterministic.

## Files

- `w6a_lib.py` — strict operational semantics (functional chart map on state pairs), exact Round-34 data/witnesses, connector-composite family `S_m`, tensor product, star/constant-map builders, fixed-layout search.
- `experiment.py` — runs all sections below and writes `results.json`.
- `independent_check.py` — from-scratch verifier (does not import `experiment.py` or `w6a_lib.py`); 184 checks; exits 0 iff all pass.
- `r12_strict_recheck.py` — side check that re-runs Wave-5 R12's two exhaustive boxes under the strict functional-chart verifier (loads R12 read-only and monkey-patches `verify` at runtime; no prior file modified).
- `results.json` — generated exact output (26,380 bytes, SHA-256 `098ac7d4e2c9bec56a3c6f319bc55587a5dbb3ffc2efb4f984722cbbc09ed97f`).
- `tests/test_w6a_operational_premium.py` — pytest contract. **8 passed** (run 2027-01-02; includes constant-map total-profile and universal total-bound expression checks).

## Commands run

```bash
python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/experiment.py
python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/independent_check.py
python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/r12_strict_recheck.py
python3 -m pytest -q experiments/computation_as_spacetime/wave6/W6_A_operational_premium/tests/
```

Validation snapshot (2027-01-02): `experiment.py` wrote `results.json`
(26,380 bytes, SHA-256
`098ac7d4e2c9bec56a3c6f319bc55587a5dbb3ffc2efb4f984722cbbc09ed97f`);
`independent_check.py` passed **184 checks, 0 failures**;
`r12_strict_recheck.py` matched R12's committed boxes; pytest **8 passed**
in 114.51 s.

## Declared class (strict reading)

Two-component, all-shared-action deterministic specs `(R, A, masks, step, outputs, q0)` as in Wave-5 T11 §1 and Round-34 `core.py`. A realization has local output-constant supports, deterministic local transitions defined exactly on ready sets `R_s = union_{q in X_s} m(q)`, reachable state pairs, and a **functional chart map** `rho : R_rho -> Q` on state pairs. Lossless means every fiber `E_q` equals `A_q x B_q`.

**Correction found:** Wave-5 R12 `experiment.py`'s `verify` omits pair-level functionality of `rho` (it lets one state pair appear at several residuals). `w6a_lib.py` and `independent_check.py` enforce it; Round-34 `core.py` already enforced it via `qmap`. R12's two exhaustive boxes were re-run under the strict verifier (`r12_strict_recheck.py`) and are unchanged (premium 0; R3 72/576 feasible, R4 24/256), but R12's general profile claims are not inherited. Example: constant-output swap spec `R=2, A=1, full mask` is accepted at `(1,1)` by R12's permissive verifier; strict semantics rejects `(1,1)` and gives lossless `(1,2)`.

## What is proved / computed

1. **Universal bound.** `n0*n1 >= R` under functional charts; `max(n0,n1) >= ceil(sqrt R)`; for positive integers with `n0*n1 >= R`, `n0+n1 >= ceil(2*sqrt R)` (exact integer minimum: the largest product for fixed sum `s` is `floor(s^2/4)`; at `R=2` the minimum is 3 vs the naive doubled-ceiling 4). Hence `T_u >= ceil(2*sqrt R)` and `Delta_total <= 2R - ceil(2*sqrt R)`; `ceil(sqrt R) <= P_u^peak <= P_l^peak <= R`; singleton supports give a lossless `(R,R)` realization. `independent_check.py` verifies the integer min-sum identity for `R=1..500`.
2. **Round-34 block exact data.** Exact enumeration: candidate supports 22 per component; valid target-closed covers by size `[0,0,2,32,240,1089,3287]`; lossless-filter compatible family pairs total 37184, nonzero exactly at profiles satisfying `(n0>=6 and n1>=3) or (n0>=3 and n1>=6)` for `1..7`. Hence `P_u=3, T_u=6, P_l=6, T_l=9`, premium peak/total 3, matching the committed certificate; all three witnesses re-verified strictly (U(3,3): 9 pairs, join loss 1; L(6,3)/(3,6): 8 pairs, loss 0).
3. **Unbounded family `S_m`.** `m` connector-linked R34 blocks: `R=7m`, `A=8m-1`; outputs carry block label; one-way connectors `c_b` enabled only at local residual 0 of block `b`, stepping to block `b+1`. Exact:
   - `P_u^peak = 3m`, `T_u = 6m`;
   - `P_l^peak = 3m + 3*ceil(m/2) = min_k max(3m+3k, 6m-3k)`;
   - `T_l = 9m`;
   - `Delta_peak = 3*ceil(m/2) -> infinity`, `Delta_total = 3m -> infinity`.
   Lower bounds come from the block restriction lemma (outputs force block-local supports; connectors add one mask action at each `q0^b`, preserving the old all-pair guard) plus the exact R34 enumeration. Upper bounds are explicit composite witnesses verified strictly for `m=1..10`; the integer lower-bound program is checked for `m=1..10`.
4. **Tensor route (partial negative/positive).** Tensor square `S (x) S` has `R=49, A=49`, all residuals reachable. The naive product of R34 unrestricted witnesses is a valid strict `(9,9)` witness (81 pairs); mixed lossless product `(6,3)x(3,6)` is a valid lossless `(18,18)` witness (64 pairs); `(6,3)x(6,3)` is a valid lossless `(36,9)` witness. No multiplicativity lower bound for `P_l` is proved, so tensoring is not used for the unbounded claim.
5. **Star-of-corners lift counterexample.** Literal operational lift `S_m^star`: `Q=A={0..m-1}`, full masks, constant outputs, constant action maps `step(q,a_j)=j`. The star relation `E_m` can be represented at profile `(m+1,m+1)` (verified strictly for `m=2,3`, join loss `m-1`), but the spec lies in the constant-map class: `P_u = P_l = ceil(sqrt m)` and `T_u = T_l = ceil(2*sqrt m)`, peak and total premium 0. More generally any constant-map full-mask constant-output spec on `R` residuals has `P_u=P_l=ceil(sqrt R)` and `T_u=T_l=ceil(2*sqrt R)`, witnessed by the unequal grid `p=ceil(sqrt R)`, `q=ceil(R/p)` (`p q >= R`, `p+q=ceil(2*sqrt R)`); grid witnesses verified strictly for `R=1..10` (both peak and total) and `S_m^star` for `m=2..6`. The static T8 star premium does not lift to minimal-resource operational premium.
6. **Corrections to Wave-5 statements.**
   - T11 Lemma 1 (`X_{delta_i(s,a)} = sigma_a(X_s)`) is false; only containment holds. R34 U(3,3): support `{0,3,4}` under action 3 has `sigma_3={3,4}` contained strictly in target support `{0,3,4}`; also lossless `{2,5}` under action 3 maps to `{5}` strictly inside `{2,5}`.
   - T11 Theorem A (trivial step + full mask) is infeasible for `R>1` (residual reachability), and the formula computes total rather than peak.

## Scope / honesty

- Bounded exhaustive verification only; the parametric family claims are proved by the block restriction argument plus exact finite R34 enumeration and explicit witnesses, not by searching `S_m` exhaustively for large `m`.
- Cost counts only local states (`n0,n1`); action count `A` and output alphabet size are uncounted, as in the declared class. Different cost models could change the frontier.
- All results are `k=2` components, all-shared actions.
- `pytest` contract passes (8 tests; run 2027-01-02).
- The universal total-premium expression was corrected from the earlier doubled-ceiling bound to `2R - ceil(2*sqrt R)`; the stored `results.json` and `experiment.py` strings match the note.
- No physical, geometric, curvature, generativity, agency, selection or novelty claims.
