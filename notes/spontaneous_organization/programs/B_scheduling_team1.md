# Lane B Team 1 — Informational cost of scheduling

Orientation (`DIRECTION.md`): sustained organization must be separated from supplied
scheduler guidance. Alternatives: scheduler information versus endogenous typicality.
Assumptions: finite one-site-write path6/cycle6 calibration worlds, declared read/write
independence, fixed finite horizons or terminal histories, no global clock. Advance is a
general bound plus boundary examples, not theorem/test counts. Unresolved: asymptotics and
rootless worlds.

Exact prototype (all `Fraction`; code/JSON in
`experiments/spontaneous_organization/lanes/b_scheduling/`):
- Stage1 reproduced: path6 10/80, 35/160; cycle6 26/256, 212/624 goal histories.
- Terminal disruption-free: path `P_UH=P_UE=P_US=7/32`, `c=6` bits, `N_G=35`, exact
  `b_min·p=14`; cycle `P_UH=53/156`, `P_UE=P_US=11/32`, `c=9`, `N_G=212`, `b_min·p=176`.
- Baselines diverge: word TV(`P_UE`,`P_UH`)=`7/20` (path6), `21/208` (cycle6); cycle6
  class rarity `63/184`. Path6 n=6 classes all mass `1/32` yet every class varies `I`;
  class/endpoint bijection holds on path6, fails cycle6 (184 classes, 32 endpoints).
- Disruption enabled: at n=5 word TV(`P_UE`,`P_US`)≈0.208 both graphs; site clocks organize
  far less (`5/629856` vs `433/2240000` path).
- Forcing interventions: 3 (growth-only environment), 5 (disrupt enabled).

Theorem: for goal rarity `p=P_UE(G)`, `N_G` goal histories and
`c=min_{goal w} log2 b(w)`, `log2(1/p) ≤ c ≤ log2(1/p)+log2 N_G`; every goal-forcing policy
has `D_KL(P||P_UE) ≥ log2(1/p)`, equality at `P_UE(·|G)`. Conjecture: where rarity decays
faster than goal-history multiplicity grows, `c/log2(1/p)→1`.

Fairness fails: `disrupt_0,disrupt_2` plus no-op disrupt loop is weakly/strongly/Gouda fair
and avoids goal; non-goal event-strong-fair SCCs have 706/690 states, though only the
all-VAC SCC is Gouda-transition fair. Full details: lane `REPORT.md`.
