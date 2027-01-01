# E7 — Trace-fairness exact finite counterexamples (Round 3, Program E)

Working directory for Round-3 subprogram E7. Governed by `DIRECTION.md`;
conceptual/synthesis record is `notes/spontaneous_organization/round3/E7_trace_fairness_exact.md`.

## Scope and orientation (compressed)

- **Question.** Compare event/site/Gouda/weak fairness and trace-uniform vs
  enabled-event laws on exact finite worlds; test whether linearization-level
  fairness, hit status, and causal-history counts are trace-invariant; repair
  or qualify Round-2 scheduler claims.
- **Assumptions.** Finite deterministic event worlds with declared actions,
  sites, and one-site-write local-event realizations where stated; periodic
  infinite runs `w^omega`; infinite trace = labelled dependence poset and
  linearizations = linear extensions (Chaturvedi–Gelderie 2014 p.4;
  Lette–Farzan 2023 p.6); fixed independence relations are checked with the
  enabledness+commutativity condition before periodic trace classes are used.
  No global clock, metric, geometry, physical or novelty claim is made.
- **Advance / boundary / failure.** Exact witnesses separate Gouda state-pair
  fairness from action-labelled GF, event-strong/weak and site fairness; show
  enabledness- and transition-based fairness can differ across linearizations
  of one infinite trace while support-based site/unconditional fairness is
  invariant; show `P_T` is ill-defined for ever-hit events; show `P_T` and
  `P_E` can reverse the ranking of disjoint trace-invariant outcomes; verify
  Round-2 `T1(k)` and D5/D8 computations and qualify their scopes. Failure
  would be an unsound trace quotient, a violated probability identity, or an
  uncorrected contradiction in a Round-2 number (none found).
- **Counts are scaffolding.** The search counts, test count and checker count
  are verification scaffolding, not progress measures.
- **Open.** Infinite-horizon per-step KL and general infinite-state fairness;
  fully general trace-level fairness theory on arbitrary asynchronous
  transition systems with conflict; endogenous self-paid scheduling budgets.

## Files

- `e7_core.py` — worlds, operational trace quotient, periodic fairness
  predicates, exact laws/lifts, bounded exhaustive searches.
- `run_e7.py` — builds named witnesses, runs searches, writes
  `data/e7_results.json` and `E7_MANIFEST.json`.
- `verify_e7.py` — independent verifier (does not import `e7_core`); recomputes
  every load-bearing value from raw transition tables.
- `test_e7.py` — pytest unit tests.
- `data/e7_results.json` — exact outputs.
- `E7_MANIFEST.json` — sha256 hashes and command record.

## Reproduce / verify

```bash
cd /home/erikg/causal-fabric
PYTHONDONTWRITEBYTECODE=1 python3 \
  experiments/spontaneous_organization/round3/e_scheduler/trace_fair/run_e7.py
PYTHONDONTWRITEBYTECODE=1 python3 \
  experiments/spontaneous_organization/round3/e_scheduler/trace_fair/verify_e7.py
cd experiments/spontaneous_organization/round3/e_scheduler/trace_fair
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider test_e7.py
```

Expected: run writes results; verifier `CHECKS 143 ERRORS 0 / PASS`; pytest
`10 passed`.

## Exact results at a glance

- **GF non-invariance (resolves T7 open question).** `W_GF2`: states 0,1;
  `a` identity, `b` toggles. Trace `[a^2 b^2]` has 6 linearizations; periodic
  `abab`, `baba` are Gouda/action GF-fair, `aabb,abba,baab,bbaa` are not
  (2/6); ESF/EWF agree on all 6. Every-linearization GF is false, some is true.
- **ESF / enabled-site non-invariance.** `W_ESF3`: states 0,1,2; `a=+1`,
  `b=-1` mod 3; `c` enabled only at 2. Trace `[ab]={ab,ba}`: `ab^w` ESF true,
  `ba^w` ESF false; enabled-site status also differs; EWF true both; GF false
  both.
- **EWF non-invariance.** `W_EWF3`: same commuting permutations; `c` enabled
  at 0 and 2 only. `ab^w` EWF true, `ba^w` EWF false; ESF false both.
- **Gouda GF vs event/site fairness.** `W_D5_parallel`: one state, `a,b` both
  self-loop. `a^w`: Gouda state-pair GF true; action-labelled GF, ESF, EWF
  false; with `b` at another site, enabled-site and site fairness false.
  Gouda 2001 p.120 state-pair transitions collapse parallel events; Dubois–
  Tixeuil 2011 Def.5/Prop.2 (p.6–8) has transitions `(gamma,gamma')` so its
  `GF implies SF` theorem does not transfer to label-distinct parallel events.
- **Bounded search.** Exhaustive over n=2,3 with total commuting `a,b` and
  arbitrary partial `c` (10+141 commuting pairs, 90+9024 worlds, 79,306
  linearization evaluations, 258,320 ordered pairs, cycles L<=4): first ESF,
  EWF, enabled-site differences at n=3,L=2; first GF differences at n=2,L=4;
  zero differences for support-based `sitefair` and `uncond_event`.
- **Laws.** `W_inhom` (two-bit local world, complete H={ab,ac,ba}): P_E
  `1/4,1/4,1/2`; P_T `1/2` per two traces; P_W `1/3`; event `b fired` has
  P_E=3/4, P_W=2/3, P_T=1/2; P_E weights within trace 1/3 vs 2/3; lift changes
  N_eff/c0 (P_E N_eff=3/2; uniform-lift N_eff=2,c0=2; atomic N_eff=1,c0=1);
  ever-hit state 01 is not trace-invariant (P_T undefined; P_E=1/2,P_W=1/3,
  uniform lift=1/4, atomic=0 or 1/2 by representative).
- **Law reversal.** `W_REV1` (one state, three commuting self-loops, L=2):
  `|H|=9`, `|T|=6`, class sizes 1,1,1,2,2,2. Event A = {aa,bb,cc} (3 traces),
  event B = {ab/ba,ac/ca} (2 traces): P_T(A)=1/2>1/3=P_T(B) but
  P_E(A)=1/3<4/9=P_E(B); P_W=P_E here.
- **T1(k).** Independently recomputed k=2..6: `|H|=k! sum 1/j!`, `|T|=2^k`,
  P_T=2^-k, P_E=1/(k+1), P_W=k!/|H|; N_eff=k! under P_W/P_E/uniform-lift P_T,
  1 under class-atomic; E4 table values match exactly (k=2..6).
- **D8.** Exact absorption p00=p10=1; fair avoiding `(ar)^w` has site-fair
  stuttering schedule `[S1,S2]^w`, EWF true, ESF/GF false, prefix probability
  2^(-n)->0. D5/D8 checks stored in JSON.
