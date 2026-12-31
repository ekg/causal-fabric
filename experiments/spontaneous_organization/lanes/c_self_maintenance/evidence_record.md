# Evidence record — Lane C team 1 (self-maintaining causal fabric)

All numbers are exact finite-enumeration results from
`experiments/spontaneous_organization/lanes/c_self_maintenance/data/results.json`
and `data/raw.json`; no Monte Carlo or floating-point frontier claims.
Unblinded single-team lane run (deviations in `manifest.json`).

## Artifacts and SHA-256

| file | sha256 |
|---|---|
| `c_world.py` | `74f9e52fb9fe36456081ee98f19e21511aba12888b7d11fc2174495e48a22232` |
| `build_study.py` | `0bc551101cc36e12f1c6a0f7cde737ab68774ebe6e7a8eb985e8961f829a230c` |
| `test_c_lane.py` | `5dd28a348b2f887d2820158f41dfbb43c9865203a64ac2a355da4360b230353f` |
| `visualize.py` | `3a5750a7f288da7b4fbaed55cdaa55c6ef8a7e1b5615f64871b0763853f226cb` |
| `data/raw.json` | `fd3be82da3108b170da06aab167db7c22b80db2cc772b13323bb4decc6ab8c22` |
| `data/results.json` | `33d9f8a587fc7c2c84960de1646f9c5d59c43d7ebc5da8348827ddbd5b718def` |
| `visualizations/lane_c_self_maintenance.svg` | `0f0e00908c07ec86197235d380cf7807122b24e02fd80d8d69d77333d68a7e31` |
| `visualizations/metadata.json` | `201846c139dd96cbaea7cffe3b72b7bda87a9355c124116213195b3d05b6b962` |
| `prereg.json` | `ab526822deec4bcb70356937a0832af67ce5603a5e7cdf7afb9e635ae3c9c536` |
| `claims.tsv` | `148b784b5ab474b74de626a7737dcf5c0c5a5f83036b950d555a7241a73fa24b` |
| `dispositions.md` | `15691602e8216deceaf660f73d1832b9d6f153d44d037b60d11fd442ffd975c7` |
| `ORIENTATION.md` | `5a2a0cc82cd8c07623603d4b4cbd18b06033f77afb491039cb196d89e18c369b` |
| `LITERATURE.md` | `5fc6e51a0b0153302f516348eb3a78787f2b6833db5dcd7432f542634b8f554e` |
| `notes/spontaneous_organization/programs/C_self_maintenance_team1.md` | `a90884760a880fbccff331949c9be190695895fc5378f2d4d9b98d67e858a9bc` |

Frozen adaptive input read only (not written by this lane):
`experiments/autonomous_organization/dialectic/stage1/adaptive_topology_organization.py`
and `.../data/results.json`; the latter SHA-256 was recorded inside
`results.json.adaptive_contrast_read_only.source_results_sha256`.

## Commands and exact result lines

Run from repository root with:
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=experiments/spontaneous_organization/lanes/c_self_maintenance:experiments/autonomous_organization`.

1. `python experiments/spontaneous_organization/lanes/c_self_maintenance/build_study.py`
   exited 0 and printed:
   - `law_symmetry_n4_equivariant: true` (24 permutations, 9,517,824 state/action checks, 0 mismatches)
   - `seed_profiles_identical: true`
   - `cycle_restore: "8/8"`
   - `potential_damaged_constructive_min: {"complete":3,"ring":5,"path":null,"two_pairs":null}`
   - `potential_damaged_all_actions_min: {"complete":3,"ring":3,"path":3,"two_pairs":3}`
   - `K4_damage_constructive: {"0":2550,"1":2760,"3":54,"unrecoverable":288}`
   - `K4_damage_all_actions: {"0":2550,"1":3048,"3":54}`
   - `equal_cost_retain_vs_remove_success: {"retained":true,"altered":false}`
   - `equal_cost_maintain_vs_decay_success: {"retained":true,"altered":false}`
   - `no_renew_vs_L1_isomorphic: true`
   - `raw_sha256: fd3be82d...`; `results_sha256: 33d9f8a5...` (reproduced identically on rerun)
   - `adaptive_contrast`: `actions_with_renew_or_decay: []`,
     `highest_seed_3_goal_reachable: false`,
     `lower_active_higher_inactive_bond_01_enabled: true`,
     `higher_active_lower_inactive_bond_01_enabled: false`.

2. `python experiments/spontaneous_organization/lanes/c_self_maintenance/visualize.py`
   and `... visualize.py --check` exited 0:
   - `raw data/raw.json sha256 match=True`
   - `figure visualizations/lane_c_self_maintenance.svg exists=True sha256_match=True accessible_tokens=True`
   - `metadata check PASS`

3. `python -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/c_self_maintenance/test_c_lane.py`
   exited 0:
   - `9 passed in 34.87s`

## Key exact numbers

- **Symmetry / no privileged index.** K4 S4: 24 permutations, 9,517,824
  checks, 0 mismatches. C4 Aut(P)=D4 order 8, single node orbit, 248,832
  checks, 0 mismatches. P4 Aut(P) order 2, node orbits {0,3}/{1,2}, 16,416
  checks, 0 mismatches. K3 all 6 permutations, 23,328 checks, 0 mismatches.
  All four K4 single-seed starts: 11,664 reachable states, 716 reachable
  closed collectives, min 2 events; seed 3 witness `grow_03, conduct_3_to_0`.
  All-inactive: 0 enabled actions, no reachable goal.

- **Closed/regenerative ring S_cycle** (4 nodes active, 4 cycle edges
  lifetime 2): all 8 single active-site decay events have exact 1-event
  restoration identical state (node decay -> conduct; edge decay -> renew).
  Distinct-site bursts k=1..8: cases 8/28/56/70/56/28/8/1, unrecoverable
  0/0/0/1/4/6/4/1; k=4 unrecoverable case is exactly all four nodes decayed.
  Repeated same-edge decay: after 1 decay closed collective cost 0; after 2
  decays (edge unavailable) closed collective still true at cost 0 but
  cycle_core false, constructive min None.

- **Tree S_tree (P4 path, all active, lifetimes 2):** 7/7 single active-site
  decays exact-restorable in 1 event. After 2 decays on bridge edge 01: all
  4 nodes active, closed_collective false, constructive min None. Repeated
  edge decay to unavailable: closed min None at 2 decays.

- **Supplied potential vs generated connectivity.** Identical damaged state
  active {0,1}, no edges: constructive min K4=3 (`grow_02,grow_12,conduct_0_to_2`),
  C4=5 (`grow_03,conduct_0_to_3,grow_12,grow_23,conduct_1_to_2`), P4=None,
  2K2=None. All-actions min (decay allowed as repair): all four = 3.
  K4 max active nodes in closed collective = 4; 2K2 max = 2. Potential pair
  counts 6/4/3/2; at first K4 goal generated active edges = 1 < 6.

- **Rule ablations K4 L=2 (same n,P,seed,L).** base: 716 goals, 5652 damage
  cases {0:2550,1:2760,3:54,unrecoverable:288}. no_grow/no_conduct/
  grow_both_active: 0 goals. no_renew: 60 goals, 398 cases
  {0:96,1:212,3:30,unrecoverable:60}, exactly isomorphic to base L=1
  (1024 reachable states, 60 goals, 398 cases same histogram). no_decay:
  0 damage cases (static persistence negative). no_edge_decay: 2688 node
  cases all cost 1. no_node_decay: 2838 edge cases {0:2511,3:39,unrecoverable:288}.

- **Finite-horizon uniform enabled-event control (n=3 K3).** Planner min 2
  (`grow_01,conduct_0_to_1`). Exact hit-goal probability by H=1,2,3,4:
  0/1, 1/6, 1/6, 29/126. Exact all-inactive probability at H:
  1/3, 1/3, 5/9, 5/9. Horizon-bounded only.

- **Adaptive read-only calibration numbers.** Highest seed 3 goal unreachable
  (2 states explored); bond_01 enabled only lower-active/higher-inactive;
  zero action names containing renew/decay; saved results: 38 reachable goal
  states, 296 damage cases, 38 unrecoverable all node-0 disruption;
  potential structure `all_pairs_complete_supplied`.

## Primary-source evidence

See `LITERATURE.md`: full-text read of Varela et al. 1974, McMullin & Varela
1997, Fontana & Buss 1994, Dittrich & Speroni di Fenizio 2007 preprint,
Hordijk et al. 2010, Ruiz-Mirazo & Moreno 2004, Dijkstra 1974; abstract-level
only for Montévil & Mossio 2015 (explicitly qualified). Exact bibliography,
URLs, definitions/quotes, page/section locations are recorded there.
