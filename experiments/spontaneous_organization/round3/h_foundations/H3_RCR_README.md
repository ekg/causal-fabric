# H3 — Reservoir-Closure Rewriting (RCR) exact artifacts

Additive Round-3 Program H artifacts for the third independent foundation in
`notes/spontaneous_organization/round3/H3_third_foundation.md`.  Nothing in
this directory changes or imports Round-2 H1/OCS or H2/CSM; the shared
Petri-net definitions are cited to the public literature (Heiner–Gilbert–
Donaldson 2008; Esparza 2019; Rakow 2011) and no novelty claim is made for
traps, siphons, P-invariants, reachability or fairness machinery.

## Files

- `rcr_core.py` — finite multiset-rewriting world definitions, exact
  incidence/P-invariant (conic feasibility) calculation, trap/siphon
  enumeration, reachability graph, SCCs, cycle/fairness profiles, and the
  exact one-token minimality enumeration.
- `run_rcr.py` — deterministic generator of
  `data/rcr_exact_results.json`.
- `verify_rcr.py` — independent verifier reading only the JSON and
  recomputing structural sets, P-invariant supports by extreme-ray
  enumeration, reachability/SCC, cycle fairness, state-equation, extension,
  generativity and minimality claims (609 exact checks; no third-party
  dependencies).
- `tests/test_rcr.py` — 19 pytest regressions.
- `data/rcr_exact_results.json` — exact committed results.

## Commands

```bash
cd experiments/spontaneous_organization/round3/h_foundations
PYTHONDONTWRITEBYTECODE=1 python3 run_rcr.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_rcr.py
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_rcr.py
```

## Headline exact results

- 18 exact worlds.  Minimal active nondegenerate oscillator `W_osc`: two
  places, two events, one token; exhaustive one-token ordinary enumeration
  over `|P|<=2, |E|<=2` gives 24 worlds and exactly 2 active marking-changing
  worlds (the two labelings of the `a<->b` oscillator).
- `W_static` (marked trap, no activity) and `W_noise` (fair self-loop cycle
  with constant marking, `nondegenerate=false`) both have a marked trap and a
  P-invariant; static/noisy activity is not sustaining turnover.
- `W_die` preserves total token count (P-invariant on `{a,b}`) but reaches a
  dead terminal and has no marked minimal trap; `W_vanish` has no nonempty trap
  and reaches the empty marking.
- `W_seed_gap` has a proper trap+siphon+P-invariant support `{a,b}` that is an
  initially empty siphon: structurally closed/self-maintaining but causally
  unreachable from `m0={c}`.
- `W_fair`: the weak-fair cycle `r1,r2` (states `a<->b`) avoids `r3`,
  but every `r3`-avoiding simple cycle enables `r3` somewhere; strong fairness
  (and a positive kernel) forces all four events.  Weak fairness admits a
  turnover cycle that does not produce `c`, so the only marked minimal trap
  `{a,b,c}` is not self-producing under weak fairness.
- `W_generate`: 7 reachable states, two minimal traps `{a,b}` and `{c,d}`;
  `Q={a,b}` is marked initially, `Q'={c,d}` is not.  Word `r1,g` reaches
  `a=1,c=1` marking both.  Every `g`-avoiding simple cycle enables `g`
  somewhere; strong fairness / positive stochastic kernel forces the
  generative step, while a weak-fair `r1,r2` cycle avoids it.  Ablating the
  initial `Q` tokens makes `Q'` unreachable.  `Q` remains a trap after `g`.
- `W_state_gap`: firing vector `(t1,t2)=(1,1)` satisfies the state equation
  for target `(x,y,r)=(1,1,1)`, but only `m0={r:1}` is reachable (`t1,t2` both
  disabled).  State equation is necessary but not sufficient.
- `W_latent`: `p` is marked in every reachable marking while `{p}` is not a
  trap and no marked minimal trap contains `p`; trap persistence is sufficient
  but not necessary at a fixed marking.
- `W_common_no_pinv`: proper marked minimal trap+siphon `{x,y}` with no
  supported P-invariant; only inert `s` supports a P-invariant.  `W_generate`
  similarly has trap+siphon `{a,b}` not itself a P-invariant support.
- Independence witnesses: `W_product_closed_not_trap` (`{a,b}` product-closed
  but not trap), `W_add_preserves` (`{a,b}` trap but not product-closed,
  preserving extension), `W_add_destroys` (leak destroys trap; terminal `c`),
  `W_trap_not_siphon`, `W_siph_not_trap`; trap/siphon intersection failures in
  `W_trap_intersection` / `W_siphon_intersection`.
- Directed accessibility is not a metric: `W_die` `a->b` distance 1,
  `b->a` unreachable; `W_generate` `m0 -> (a=1,c=1)` distance 2, return
  unreachable; `W_seed_gap` `c -> a` unreachable; `W_fair` `a->c` 1, `c->b` 2.

Scope: finite worlds; unbounded `W_common_no_pinv` and `W_add_preserves` do not
enumerate full reachability (structural/finite-prefix claims only); no
probabilistic rates, metric, dimension, lattice, physical, quantum or
gravitational claim; no Lean or external audit loop.
