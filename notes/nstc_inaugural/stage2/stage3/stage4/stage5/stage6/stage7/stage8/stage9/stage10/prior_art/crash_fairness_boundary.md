# Prior-Art and Scope Boundary Note (Stage 10)

- Stage 8 (`Stage8ObserverGraphs.lean`) already proves weak-fair stabilization to reachable union and source-SCC iff universal certification on static graphs; Stage 9 (`Stage9ReplicationCosts.lean`) proves exact no-crash transfer count `|C|-|H|` for replicated placements. Stage 10 adapts those results to vertex deletion with survivor cuts; no novelty/priority claims beyond the declared finite model.
- Crash-recovery/distributed-consensus literature is not claimed to be superseded; Stage-10 treats one permanent crash only and does not model recovery, second crashes, membership churn, epoch changes, communication faults, failure detectors, or consensus. Open frontiers remain as listed in report/discoveries.
- Bit weights are Stage-9 declared message-weight conventions, not universal encoding optimality; path/payload witness fields are synthetic finite examples.
