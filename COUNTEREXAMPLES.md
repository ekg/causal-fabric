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
