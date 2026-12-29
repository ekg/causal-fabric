# Stage-2 Adaptive Intervention Lab

- Generator: 18 Moore worlds n=2–3, public initial traces depth 2 only, 16 held-out length-4 queries; hidden full traces/transition/output/terminal-SCC class in private file.
- Observer: `adaptive_observer.py`, standalone subprocess in temp directory with only initial public file; enumerates all consistent Moore models n≤3; passive mode predicts immediately; active mode chooses ≤3 query words from length3/4 pool maximizing reduction of target-query ambiguity via evaluator oracle JSON pipe.
- Evaluator: holds hidden truth; mediates queries, enforces query pool/budget, records transcripts; evaluates statuses unique/compatible_set/abstain; summarizes three-way per-case metrics, per-case compatible-model counts, in-class wrong cells, query counts.
- Results: passive unique9/ambiguity9/abstention0, cell unique199/compat89/abstain0, wrong0; active unique18/ambiguity0/abstention0, cell unique288/compat0/abstain0, wrong0, queries24; active reduces ambiguity.
- Adversary: 12 cases (8 unseen n=2..5 + pair45/pair23); active in-class wrong0; pair45 identical reachable behavior all words, unreachable absorbing state changes terminal-SCC class, no bounded/unbounded query resolves class; verified by evaluator/verifier.
