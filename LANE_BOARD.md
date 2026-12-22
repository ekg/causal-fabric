# Lane board — Round 1

Coordinator/integration owner: parent session. Model/thinking for all lanes: `lunaroute/deepseek-4.1-flash-1214:max`.

| Lane | Agent | Isolation | Owned files/contract | Next gate | Handoff |
|---|---|---|---|---|---|
| 1 reference | worker | managed git worktree | `experiments/reference/`, `tests/test_reference.py` | exact fixtures + tests | branch/commit + report |
| 2 matroids/stabilizers | worker | managed git worktree | `experiments/matroids/`, `tests/test_matroids.py` | formula tests + normal-form counts | branch/commit + report |
| 3 geometry/bounds + Lean | worker | managed git worktree | `experiments/geometry/`, `proofs/lean/`, `tests/test_geometry.py` | price identities + Lean build | branch/commit + report |
| 4 source audit | researcher | managed git worktree | `sources/lane4_*` | exact source ledger | files/report |
| 5 ring atlas | worker | managed git worktree | `experiments/ring_atlas/`, `tests/test_ring_atlas.py` | matched-pair candidate/negative result | branch/commit + report |
| 6 open transducer | worker | managed git worktree | `experiments/transducer/`, `tests/test_transducer.py` | gluings + causal quotient | branch/commit + report |
| 7 observability/control | worker | managed git worktree | `experiments/observability/`, `tests/test_observability.py` | exact small witnesses/policies | branch/commit + report |
| 8 composition | worker | managed git worktree | `experiments/composition/`, `tests/test_composition.py` | gluing counterexample/gate | branch/commit + report |
| 9 adversarial replication | worker | managed git worktree | `experiments/adversarial/`, `tests/test_adversarial.py` | independent checks/attacks | branch/commit + report |
| 10 frames/wiring | worker | managed git worktree | `experiments/frames/`, `tests/test_frames.py` | free vs charged frame ablation | branch/commit + report |

No two mutation lanes share a worktree. Parent retains integration, publication, and claim-disposition authority.
