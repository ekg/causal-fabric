# Lane C artifact — emergence in diverse worlds and blinded discovery labs

Files: `experiments/necessary_fabric/stage1/lane_c.py`, `lab_observer.py`, `lane_c_discovery.py`, `lab_observer_discovery.py`, `data/lab*/`.

## C1 geometric/low-diameter feature lab
Train 7 / query 7 worlds; generic query descriptions; separate `lab_observer.py` fits deterministic depth-2 threshold tree (`source_max_distance <= 3/2`, then `role_fraction <= 2/3`), commits before reveal; 7/7 exact, no confident wrong query.

## C2 diverse-rule discovery lab (held-out rule families)
- Fabrics: geometric `cycle5,path5,grid2x3`; low-diameter `star5,complete5`.
- Train: 25 worlds across 5 training rule families `const0,const1,identity,copy,or`.
- Queries: 10 worlds from held-out rule families `xor` and `majority`.
- Public data contain generic transition tables only (`id,n,action_count,initial_index,states,transitions`), no rule/fabric/label words.
- Separate stdlib-only `lab_observer_discovery.py` reads only public files, discovers terminal SCCs/core/max active supports, commits predictions before reveal.
- Exact results: 10/10 persistent_org, generative, core_size, max_active (0 mismatches). By rule: xor persistent/generative true 3/5; majority 1/5. By fabric class: geometric 2/6; low-diameter 2/4.

Finite n<=6 evidence only; terminal-SCC support is one operational discovery definition, not universal emergence or ontology.
