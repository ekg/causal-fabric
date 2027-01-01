# Round 2 Program C1 — blinded homogeneous pair-rule search

*2027-01-01, `research-worker`. Read first: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/{orientation.md,OPERATOR_DIRECTIVE.md}`,
and Round 1 Lane A `a_homogeneous/`.*

## Question and orientation record

1. **Question from `DIRECTION.md`.** Under what conditions can initially
   interchangeable components with no root, privileged site, target shape or
   installed role spontaneously form persistent organization? This program C1
   executes the still-outstanding blinded homogeneous rule search over simple
   permutation-equivariant local rules.
2. **Alternatives and assumptions.** Apparent order could come from supplied
   interaction topology (`K_n` or `C_n`, declared specializations), a
   state-label bias, initial conditions (`all0` vs fully symmetric `iid_uniform`),
   local randomness, or a single activity/heterogeneity scalar. We separate law
   symmetry, initial-condition symmetry, orbit-invariant profiles, exact
   transient/stationary regimes, and matched static/noise/consensus controls.
3. **Advance / boundary / failure.** Advance: an exhaustive exact prevalence
   map of all 360 swap-equivariant binary pair kernels with outcome weights in {0,1/2,1} (H360,
   strictly extending G36) across both fabrics and n=4..8, with exact held-out
   prediction scoring. Boundary: complete-graph spatial order is identically 0;
   most rules are frozen, noisy or active coexistence without spatial or
   cumulative organization; no rule has self-maintenance, roles or decay.
   Failure would be a root/target encoding, scalar proxy, or unblinded
   post-hoc selection; none is used.
4. **Not count-progress.** Rule/test counts, Sink SCC counts and tamper probes
   are scaffolding. The conceptual results are the symmetry-respecting exact
   regime map and the negative boundaries for what simple pair rules cannot do.
5. **Unresolved.** Supplied interaction topology is not self-generated; no
   decay/repair closure, role memory, self-enabling or unbounded cumulative
   depth exists in this class. Findings redirect toward organizations with
   explicit maintenance and generated connectivity, not more pair-rule counts.

## Roles and files

| role | file | role boundary |
|---|---|---|
| Generator | `generator.py` | enumerates H360; writes anonymous public cards + separate private rule/split spec; never scores outcomes |
| Observer/Measurement | `observer.py` | stdlib-only; reads ONLY `data/public/worlds.json` and `calibration.json`; exact orbit quotient + exact rational predictions; commits hash before reveal |
| Evaluator/Adversary | `evaluator.py` | holds private spec; independently reimplements H360 and complete/cycle quotients; computes truth, scores every committed field, runs controls and exhaustive prevalence |
| Orchestrator | `run_all.py` | runs roles in order, hashes inputs, audits observer source, checks deterministic regeneration |
| Pre-registration | `prereg.json` | fixed before the run; no amendments |
| Literature | `LITERATURE.md` | primary-source prior-art record |
| Evidence | `evidence_record.md`, `claims.tsv`, `dispositions.md`, `REPORT.md` | exact numbers, claims, dispositions |
| Raw outputs | `data/public`, `data/private`, `data/observer`, `data/evaluation` | hashes in `data/run_manifest.json` |

## Rule class and protocol

H360: all swap-equivariant binary pair kernels on `Q={0,1}` where each equal
input pair `(a,a)` has a symmetric distribution over `{same,other,split}` with
weights in `{0,1/2,1}`, and mixed input `(0,1)` has a distribution over
`{00,11,(0,1),(1,0)}` with weights in `{0,1/2,1}`; 6×6×10=360 rules (all 360
distinct). G36 is the 36-rule subset with equal options `{S,F,X}` and mixed
options `{copy0,copy1,stay,swap}`. No rule contains a site index, root, degree,
role, target shape or initial-condition reference.

Pre-registered held-out split: sort the 360 rule ids by
`SHA256('round2-c1-holdout-v1|'+rule_id)`, take first 90 as query rules; the
other 270 are public train cards at n=4,5. Query cards: 90 rules × 2 fabrics ×
n=4,5,6 plus 6 controls × 2 fabrics × n=4,5,6 = 576 cards, shuffled to anonymous
ids. Controls: identity, random_reset (outside H360), voter, split_anti (G36
XX-stay), flipboth, constant0. `iid_uniform` and `all0` initial ensembles are
both scored. All public cards contain only `n`, declared interaction kind,
event law, alphabet and exact local kernel.

## Reproduction

```bash
cd experiments/spontaneous_organization/round2/c_autonomous_discovery/c1_rule_search
python3 run_all.py
python3 -m pytest -q tests/test_c1_contract.py
```

`run_all.py` takes about 29 s (evaluator exact search summary is ~25 s).

## Headline verified results

- Exact out-of-sample scoring: **576/576 worlds exact**, **33,408/33,408
  fields match**, **0 mismatches**; all six control checks PASS; deterministic
  regeneration match True; observer source audit clean; public leak check clean.
- Exhaustive prevalence n=6: `K_6` iid: 284/360 rules reach active
  heterogeneous regimes, 76/360 frozen-only, **spatial order 0 for
  every complete-graph world**; `C_6` iid: 112 active-positive, 98 active-
  negative, 53 active-zero, 31 frozen-positive, 66 frozen-zero. All exact.
- No active homogeneous SCC occurs in any H360 world; 24/360 rules have
  complement state symmetry; 0 active self-maintenance/role/cumulative worlds.
- Static/noisy controls behave exactly as prior art predicts: identity
  frozen-only; random_reset unique active class with exactly uniform stationary
  distribution, TV=0, expected spatial order 0, disagreement 1/2; voter frozen
  homogeneous consensus; split even-cycle frozen heterogeneous with spatial
  order `(n-2)/(2(n-1))`, odd-cycle active positive `(n-3)/(2n)`.

## Scope limits

This is a mechanically role-separated single-worker run (not an independent
three-human-team triple-blind replication). `K_n` and `C_n` are supplied
potential interaction sets, not generated topology. There is no decay, repair,
role memory, self-enabling organization, unbounded cumulative depth, or
physical/quantum/gravity/agency claim.
