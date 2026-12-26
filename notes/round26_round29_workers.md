# Round 29 Worker Coverage

- **Literature / prior-art scout:** Round-29 source record reuses the Round-28
  literature scout and fetched-PDF checks (Zielonka, Genest et al.,
  Mazurkiewicz, Diekert–Métivier, Pnueli–Rosner, Finkbeiner–Schewe,
  Schewe–Finkbeiner) recorded in `sources/round26/round29/source_validation.json`;
  no new Round-29 literature-search worker was launched.
- **Independent audit/implementation/refutation worker:** shell-enabled worker
  run `d2b2e51e-99e4-4647-96b8-15e7b7b5ed14` audited candidate `706f99c`
  read-only, reproduced the six-event residual system, canonical sets,
  Bell(7) partitions and Pareto certification, cross-checked E4/E5/two-flip,
  replacement, coarser protocol, Lean compile/8-declaration audit (at that
  candidate), source hashes and preservation. Output committed verbatim as
  `notes/round26_round29_audit_worker.md`. It found no P0/P1 numerical blockers
  and reported P2 issues (canonical-block reduction wording, static parametric
  ok, stale status, dead code/nominal replacement). Those findings motivated
  the supervisor remediation and are addressed in the final revision: general
  cover lower bound with self-contained certificate/verifier, generated
  infeasible and k=3 availability cross-checks, genuinely 8-reachable
  replacement with other table unchanged, viewSet/ViewCriterion Lean rewrite
  with shared-action C3 collective refusal, k=4 parametric witness, expanded
  manuscript/report, and worker/audit files.
- **Supervisor verification:** deterministic exact lab, independent bounded
  exhaustive controls, standalone cover-certificate verifier, Lean compile and
  axiom probe, preserved Round-26/27/28 gates, Round-29 checker, pytest and
  `REPRO_JOBS=16 bash tools/reproduce.sh --quick` are run by the supervisor on
  the final tree.

Actual coverage limitation: one independent shell-enabled worker was used for
Round 29; separate parallel proof/refutation workers were not launched at this
stage, so refutation coverage consists of that worker's audit plus committed
self-contained cover certificates and independent exhaustive controls.


Final revision: second independent shell-enabled worker `051dd761` audited
commit `fdff421572d23276c2b3579fbf876f6c144df662` and returned PASS (no P0/P1;
4 P2 addressed); output committed as
`notes/round26_round29_final_audit_worker.md`. Thus final deliverables have an
independent adversarial/implementation/audit worker covering the remediation;
Round-28 scout remains literature provenance.
