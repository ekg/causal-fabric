# Reported Round-32 counterexample (verified and superseded by errata)

An external report described a counterexample to Round-32 Theorem 1 with
k=2, R=7, A=7, marginal minima (3,3), 4 candidate minimal-family pairs,
gc_pairs=0, and joint feasible.

The complete witness was subsequently supplied, independently reproduced and
certified in:
- experiments/round26_round32/counterexample.py
- experiments/round26_round32/data/counterexample_certificate.json
- tools/check_round26_round32_counterexample.py
- proofs/lean_mathlib/round26_metadata/Round32/CausalCounterexample.lean

Round-32 Theorem 1 necessity is definitively refuted; see
notes/round26_round32_counterexample_errata.md and the corrected claims ledger.
The diagnostic early-return bug (factorization_ok True when joint=True and
gc_pairs=0) was fixed in commit c80727a and audited in
notes/round26_round32_diagnostic_audit.md.
