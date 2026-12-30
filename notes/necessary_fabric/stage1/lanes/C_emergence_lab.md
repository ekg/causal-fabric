# Lane C artifact — emergence in diverse worlds and blinded lab

Files: `experiments/necessary_fabric/stage1/lane_c.py`, `lab_observer.py` (separate public-only observer module), `data/lab/public/{train,queries}.json`, `data/lab/private/hidden.json`, `data/lab/observer/{commitment,predictions}.json`, `data/raw.json`.

Families: bidirectional grids and rings plus directed path (geometric local fabrics); stars and complete graphs (non-geometric low-diameter fabrics); dying and noisy controls. Exact all-pairs operational distances are computed by BFS over singleton-source configurations and local propagation events.

Blinded roles: generator writes public train/query features and private labels separately; observer reads only public files, fits a depth-2 threshold tree, writes commitment and predictions; evaluator reveals hidden labels only after commitment. Learned tree splits on source_max_distance <= 3/2 then role_fraction <= 2/3: negative controls vs low-diameter vs geometric low-dim.

Result: 7/7 query predictions exact, including larger grid/ring/path and unseen path size; no confident wrong query. Finite-lab feature classification only; low diameter is not identified with spatial dimension or generativity (see Lane F F2).
