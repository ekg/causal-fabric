# Autonomous Organization Refocus Report

Response to operator directive. Read `DIRECTION.md`, `AGENTS.md`, and
`manuscript_necessary_fabric.md`; committed revised agenda
`AUTONOMOUS_ORGANIZATION_AGENDA.md`; all existing results preserved untouched.

## Core demonstration
Uniform local events on finite site worlds read neighbors/self and write one
site; no structures are supplied or installed. Raw monomers interact to
`nucleate` scaffold; `grow` extends/repairs scaffold; `role` forms/propagates
roles only from scaffold/role predecessor; `disrupt` removes locally.

Path6 (nucleate1,grow0,grow2,role3,role4) reaches scaffold>=3, role>=2 in 5
events; growth trace scaffold+role count 0,1,2,3,4,5 strictly cumulative; every
single-site goal damage recovers in 1 event. Identical intact cost5/profile on
cycle6, star6, grid2x3.

## Matched intact/prevented/removed
Budget5 same rules: intact reaches goal; prevented single raw never reaches
scaffold/role at any budget; removed after nucleate seed + local disrupt returns
to initial and reaches goal only at total cost7 (fails at budget5). First role
costs intact2, prevented unreachable, removed total4. Persistent scaffold thus
enables role organization and lowers resource requirements; memoryless static or
supplied structure explanations excluded.

## Principles across rules/topology/representation/scale
- Topology invariance at n=6 over path/cycle/star/grid for intact/prevented/
  removed/matched budget/first role/recovery.
- Representation relabeling preserves witness and minimum cost5.
- Lean `AutonomousOrganization.lean`: `first_writer_necessity` and
  `autonomous_accumulation_lower_bound` (new active sites <= word length);
  189 schedules n=6,8,10,12 achieve k+r lower bound (all optimal; exact n6 BFS
  matches).
- Rule counterexamples: threshold3 impossible on path degree2 but works on grid
  with 3 raw neighbors; threshold1 seeds from one raw; no-grow stops cumulative
  goal; scaffold-only role rule raises cost to6; direct_raw role rule allows
  role without scaffold (necessity conditional).
- Low-diameter star/grid share same autonomous goal/profile but no geometric
  dimension claim.

## Scope
Finite deterministic exact local-event study; stochastic/continuous/infinite
extensions and all physical/quantum/gravity lifts remain open/unclaimed. Prior
necessary-fabric Stages 1-5 and geometry artifacts preserved byte-identically.
