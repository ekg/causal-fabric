# D2 — Minimal self-maintaining causal organizations (Round 2, Program D)

*Single-worker, unblinded finite calibration study. Additive; no audit loop.
Governing vision: `DIRECTION.md`; Round-2 scope:
`notes/spontaneous_organization/round2/orientation.md` and
`OPERATOR_DIRECTIVE.md`. No physical, quantum, gravitational, agency,
evolutionary-selection or novelty claim is made. No stochastic, asymptotic,
infinite or fair-schedule claim is made.*

## Files

| File | Role |
|---|---|
| `d2_model.py` | Finite local-event world semantics (one-site writes, partial deterministic local rules), exact state graph, operational closure/repair/guard/gateway predicates, minimal-core and ablation routines. |
| `d2_worlds.py` | Ten exact finite witness worlds (mutual two-role core, same-type copies, bootstrap marker, two independent cycles, self-guard refresh-only, unguarded setter, static identity, maintenance+extension, extension-only, toggle noise) plus declared target predicates, reference states, gateway and formation checks. |
| `d2_exhaustive.py` | Exhaustive architecture-library check for n=2 (64 worlds) and n=3 (4,096 worlds): 2 decays + n(n−1) guarded copies + n unguarded setters event library. |
| `d2_study.py` | Builds `data/d2_results.json` deterministically; `--check` verifies freshness. |
| `d2_test.py` | Pytest exact assertions on all witness worlds and the exhaustive family (10 tests). |
| `d2_verify.py` | Manual-expectation validator + exact recomputation equality + 19 tamper probes. |
| `data/d2_results.json` | Complete exact finite results incl. every nonempty subset truth table. |

## Run

```bash
cd experiments/spontaneous_organization/round2/d_organizational_necessity
python3 d2_study.py --check
python3 -m pytest -q d2_test.py
python3 d2_verify.py
```

The note `notes/spontaneous_organization/round2/D2_minimal_self_maintaining.md`
contains the definitions, exact results, proofs, counterexamples and
primary-source literature comparison.

## One-paragraph summary

For a nonempty role-site set `K` in a finite one-site-write local-event world,
`d2_model.py` separates: static `type_closure`, `leak_free` closure,
single-loss `regenerative_closure`, one-shot single-site `repair` of `Collect(K)`,
and Team-1-style `d_closure` of the whole repair attractor `Attr(K)`. It also
separates `guarded_local` (maintenance-local self-enabling guard),
`guarded_global`, and ablation `gateway` (K present enables capability G;
K ablated does not). Minimal cores are inclusion-minimal nonempty `K`.
Exact enumeration shows: guarded singleton regenerative cores do not exist
(12,416 cases, 0 violations); in guarded worlds with single-site damage no
nonempty `Attr(K)` is D-closed (3,632 cases, 0 violations; 17,320 unguarded
positive controls); minimal sufficient cores can be multiple with empty
intersection; state-ablation cuts, production-rule ablation cuts and
predicate-encoded cuts give different necessity verdicts; and bootstrap,
refresh-only, static, unguarded and noisy controls exhibit distinct
incidental-core failure modes.

## Scope / not claimed

- Finite deterministic worlds only; no clock, metric, lattice, topology,
  probability law, scheduler fairness, typicality or extinction statistics.
- "Minimal core" is relative to the declared role-occurrence universe, target
  predicate, damage family, guard predicate and ablation semantics; the study
  demonstrates this dependence rather than fixing a canonical notion.
- No blind discovery, independent team, novelty claim or physical lift.
