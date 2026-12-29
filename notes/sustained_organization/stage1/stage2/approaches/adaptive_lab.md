# Stage-2 Adaptive Intervention Lab (Disjoint Queries)

- Generator: 18 Moore worlds n=2–3; public depth-2 traces + 16 target length-4 queries; hidden full traces/transition/output/terminal-SCC class private.
- Observer: isolated temp dir with initial public file only; version space all consistent Moore models n≤3; passive predicts immediately; active selects ≤3 queries from **length-3 pool only**, strictly disjoint from scored length-4 target cells; queries selected to minimize target prediction ambiguity.
- Evaluator: holds hidden; mediates length-3 oracle trace responses over JSON pipes; records raw predictions/transcripts; evaluates unique/compatible_set/abstain per cell and case; enforces query pool and disjointness; per-case compatible model counts.
- Results: passive unique9/ambiguity9/abstention0, cells199/89/0, wrong0; active unique10/ambiguity8/abstention0, cells271/17/0, wrong0, queries25; active reduces ambiguity without target-cell leakage.
- Adversary: 12 cases (8 unseen n=2..5 + pair45/pair23); active in-class wrong0; pair45 identical reachable behavior all words, unreachable state 4 changes terminal-SCC class; no bounded/unbounded query resolves class.
