# Round 32 Diagnostic and Early-Success Audit

## Bug fixed

`experiments/round26_round32/core.py:factorization_diagnostics` previously
returned `factorization_ok: True` immediately when `joint_profile_feasible`
was true but `gc_exists` found no guard-compatible family (`g['families'] is
None`). That branch is exactly a counterexample to the factorization criterion.
It now:
- computes the joint-witness support diagnostics,
- sets `factorization_ok=False`,
- sets `reason='joint_feasible_without_gc_family'`.

The counterexample was reproduced after this fix with
`order_ok=False` and `factorization_ok=False`.

`experiments/round26_round32/verifier.py:verify_factorization_certificate`
was also corrected: a valid joint-feasible/gc=0 certificate is now accepted as
a counterexample (with `counterexample=True`) instead of being rejected as a
diagnostic mismatch; certificates for joint-feasible profiles with gc>0 must
still have zero unreachable/multi-intersection diagnostics.

## Other branches inspected

- Round-31 `lab._guard_case`: computes `ok=(gc_pairs>0)==joint` without an
  early success; the reported R=7 counterexample would set `ok=False`.
- Round-31 `core.gc_exists`: returns `ok=False` for marginal infeasibility
  rather than success, and reports `families=None` when gc_pairs=0.
- Round-30 `joint_profile_feasible`: returns explicit infeasible reasons when
  exhausted/option-capped; no silent success found.
- Round-32 k=3/cutoff/verifier checks: `lab.projection_check`,
  `lab.cutoff_check`, and the independent verifier replay all require explicit
  valid windows/networks and reject tampered fields; re-run after counterexample
  remediation: 4/4 lane checks still pass for their scoped finite domains.
- Earlier exhaustive R=2,A=2 sweeps remain valid finite results but only cover
  that domain and earlier diagnostics did not inspect all joint realizations;
  they must not be cited as general proof of factorization.

## Scope

The audit fixes success-reporting/accounting bugs; it does not alter the
historical Round-32 positive claims, which are corrected in the additive errata
note. No analogous silent-success branch was found in the preserved
Round-26–Round-31 checkers; they remain gated unchanged.
