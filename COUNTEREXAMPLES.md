# Counterexamples (living)

Statuses follow the integrated claim ledger. A row is a counterexample only when a concrete witness falsifies the claim over its stated model.

## Clock/free-clock boundaries

- Round 6 `chain_family(T)`: free-clock cost 0 bits vs time-invariant cost \(\lceil\log_2 T\rceil\) bits — falsifies the assumption that free-clock and time-invariant realizations have equal cost.
- Transient chain \(0^{T-1}1\): one state per layer free-clock vs \(T\) states time-invariant.
- Any explicit clock port must charge phase labels/program; if uncharged, the free-clock subsidy reappears.

## Compressed spacetime prediction

- Naive Rule-90 Frobenius expansion has \(2^{\mathrm{popcount}(T)}\) support; at \(T=2^k-1\) this is \(\Theta(T)\), so support enumeration cannot prove poly\((g,\log N,\log T)\).
- Explicit-row Rule 110 prediction is P-complete for unary \(T\) and PSPACE-complete for binary \(T\) (external literature; source audit needed); poly\((g,\log N,\log T)\) for a universal fixed rule with \(g\approx N\) would contradict P≠PSPACE.
- Nonlinear Rule 110 expanded under tested grammar representations while additive rules compressed; this is an empirical warning, not a hardness theorem.

## Contextual/other collapse boundaries

- Round 3–5 witnesses where cut-identical systems differ in output behavior or under partial observation; response-equality collapse; port-rebundling collapse of Rules 90/102; causal-state count vs minimal generator size separation (2-state HMM, \(q\) causal states).
- Round 6 time-invariant bound, partial-observation strict \(D_{\mathrm{ow}}<C_{\mathrm{arb}}<Q_{\mathrm{lit}}\) witness, and ordering reversals.

Add each new witness with: claim id, model, exact witness, verification file/line, and what assumption/claim it refutes.


## Round-8 selected frontier witnesses (target A and cross-lane negatives)

- **Rt8-A3-edge (refuted unqualified implementation, repaired):** `nvars=0, clauses=[[]]` gives weights `[1,2]`, target `4`, old `B=4` (`target>=B`), word length `N=16`, `T=12`, ones `{0,5,10,15}`; ring Rule 60/90/102 outputs `1` vs SAT/subset parity `0`, cones outside block. Repaired by `B=2^L>max(sum,target)` and empty-formula/empty-clause handling (A3 core, claim `AB-19`). Verification: `experiments/round8_additive_adv/a3_audit.py`.
- **Rt8-A1-edge (refuted unqualified implementation, repaired):** no-gate circuit `n_inputs=2, gates=[], output_var=0`; old `num_vars=1` gave subset parity 1/count 1 vs circuit parity 0/count 2. Repaired by requiring `output_var<n_inputs` and `num_vars=n_inputs` (A1 core, claim `A1-C10`). Verification: `tests/test_round8_additive_theory.py::test_no_gates_edge_allocator_fix`.
- **Rt8-A1-surrogate (prototype only):** early selector-ID collision on `NOT(x1)->2; NOT(x0)->3` gave parity mismatch 1 vs 0; corrected allocator matches, preserved as `A1-C7`.
- **Rt8-C4/C1 (scoped qualifiers):** HIDDEN output traces `HIDDEN,HIDDEN` vs `HIDDEN,0` agree under observation-respecting equality but raw reading differs; `R_h1`/`R_h2` finite-horizon depth profiles give `C_arb=1` vs `C_quot=2/3` and refute C1-7 interface-testing equality as stated; C1 survives only with fixed-context/profile-relative qualifiers.
- **Rt8-B4 (literal claim refutations):** `seed+padding` with `seed=[0,1,0,1]`, pad 0, width 4 is pure periodic (period 2) despite width `<2|seed|`; `encode_slp_description` is not self-contained (builder `[sym0,sym1,cat(0,1)]` gives identical 13-bit description for `root=2` vs `root=0`). H1/H110-ring remains conjectural.
- **Rt8-rule150:** bounded scan is not hardness; Rule 150/105 remain open. No hardness inference from the failed subcube search.
