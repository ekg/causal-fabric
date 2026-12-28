# Stage-10 Internal Scope and Verifier Checklist

- Single permanent crash only, time zero or finite prefix, >=1 survivor; fixed epoch/roster/essential obligations; survivor fair continuation on induced graph.
- Lean compiled rc0 standard axioms only; required seven declarations present, no sorry/admit/native_decide/unsafe/axiom.
- Verifier independent: reconstructs pinned inputs/messages/tables, enumerates no-crash 2,363,904 + time-zero 7,091,712 cases, BFS pre-crash states/costs, validates all witness topology/masks/holdings/timing/cost metadata, rejects 32/32 corruptions including internally consistent input substitution.
- Results summary: zero all mismatches; Stage-9 no-crash totals reproduced; pre-crash distinct states 512/4096, instances 2832/43410, prefix/suffix/total transfers 52776/19320/72096, bits 572448.
- Stage-9 corrections recorded additively (23/23 mutations, final approval APPROVE) without changing approved computation.
