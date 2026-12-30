# Lane D artifact — common fabric and dynamical geometry response

Files: `experiments/necessary_fabric/stage1/lane_d.py`, `core.py`, `data/raw.json`.

Controlled 8-signal-site fabrics (each 9 local sites including one persistent flag site), exact local-event propagation distances:
- Geometric directed ring, base source-0 distances [0,1,2,3,4,5,6,7]; installing persistent shortcut 0->4 gives [0,1,2,3,1,2,3,4]; source sum 28->16 (delta 12), pair 0->4 4->1, all-pairs sum 224->194; removal restores baseline.
- Non-geometric low-diameter star (hub 0, leaves 1..7), hub-source distances all 1 (sum 7 unchanged); leaf-1 source base [1,0,2,2,2,2,2,2] sum 13, with persistent link leaf1->leaf2 [1,0,1,2,2,2,2,2] sum 12 (delta 1); diameter stays 2; all-pairs sum 98->97.

Geometry layers: a fixed external observer reading only signal sites and issuing propagation/install/remove actions (excluding internal short_forward) is exactly bisimilar between baseline and shortcut-installed state (relation size 24), yet internal organization-relative geometry gives 0->4 distance 4 baseline vs 1 after shortcut. No metric, dimension, curvature or physical geometry is claimed; this is a finite operational accessibility response finding isolating external vs internal geometry.
