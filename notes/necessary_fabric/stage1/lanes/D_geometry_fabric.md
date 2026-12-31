# Lane D artifact — common fabric, dynamical geometry response, adaptive network

Files: `experiments/necessary_fabric/stage1/lane_d.py`, `core.py`, `data/raw.json`.

Matched 8-signal-site fabrics (9 local sites including one persistent flag site), exact local-event propagation:
- Geometric directed ring: source-0 base `[0,1,2,3,4,5,6,7]`, shortcut `[0,1,2,3,1,2,3,4]`; sum 28->16 delta12; all-pairs 224->194 delta30; pair 0->4 4->1; removal restores baseline.
- Low-diameter star: hub source `[0,1,1,1,1,1,1,1]` delta0; leaf-1 `[1,0,2,2,2,2,2,2] -> [1,0,1,2,2,2,2,2]` sum13->12 delta1, pair 1->2 2->1; all-pairs 98->97; diameter 2->2.
- Full-interface signal observer (all actions including short_forward): not equivalent, witness `["short_forward"]`, relation size 4. Reading flag separates at empty word. Restricted interface excluding short_forward: equivalent, relation size 24. Fixed supplied-topology model reports 0->4=4 vs internal organization-relative geometry 1.
- Adaptive topology-register world: signal sites 0..3 and registers 4..7 for links 0->1,1->2,2->3,0->2; initial active edges `[[0,1],[1,2],[2,3]]`, distances `[0,1,2,3]`; install adds `[0,2]`, distances `[0,1,1,2]`; remove returns initial state and `[0,1,2,3]`.

No metric, dimension, curvature or physical geometry claim; finite operational accessibility response only.
