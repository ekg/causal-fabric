# Autonomous Organization Assumptions

- Finite deterministic asynchronous local-event semantics (autonomy_core.py):
  events read declared neighbor/self sites, write at most one site; no primitive
  global clock/metric/lattice; histories are finite event words with event count 1.
- State values: vacant0, raw monomer1, persistent scaffold2, persistent role3.
  Initial conditions contain raw monomers only; no scaffold/role supplied.
- Uniform local rules per site: nucleate (old vacant, >=threshold raw neighbors),
  grow (old vacant/raw, adjacent scaffold), role (old vacant/raw, adjacent
  scaffold/role successor), disrupt (site->vacant). Rule variants alter threshold,
  allow_grow, or role rule.
- Goal: scaffold_count>=3 and role_count>=2 unless otherwise stated; matched
  budget5; removed prefix nucleate_seed then disrupt_seed with same rules.
- Scale schedules symbolic for n=6,8,10,12; exact BFS only n=6 finite state
  space; infinite/stochastic/continuous extensions open/scoped.
- Lean first-writer/accumulation theorem assumes arbitrary finite local-event
  worlds/one-site writes; correspondence to autonomy_worlds via same local-event
  semantics; no custom axioms.
- No physical/quantum/gravity/agency/selection claim; low diameter not equated
  with dimension; all existing results untouched.
