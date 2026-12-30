# Stage 2 Discoveries — Necessary Causal Geometry

## Findings
- 25 parameter instances n=3..5: 11 distance-coincidence worlds (copy chain, directed copy cycle, star n4/n5, static/noisy/clean) and 14 exact counterexamples. Full-access copy chains/cycles have d_op=d_dep=d_supplied (chain v-u, cycle forward distance). Hidden supplied edge: supplied None vs op/dep1. Dead supplied shortcut 0->n-1: supplied1 vs op/dep n-1 with word [1..n-1]. Restricted access: op None for inaccessible endpoints. Guarded gate=0 slice: op None despite finite dependency path.
- Exact stochastic repair: p=1/2 h1=6/7,h2=4/7 trap{3}; p=2/3 h1=12/13,h2=8/13 trap{3}; p=1 h1=h2=1 no trap; rows sum1/harmonic exact.
- Committed-class blinded lab: H of 9 worlds committed (hash) before held-out param families generated; in-class 6912/6912 correct,0 wrong,0 abstain,2 unique class/7 ambiguity; held-out 2 cases1536 cells: 1/2 out-of-class detected/abstained768, 1 exact candidate match predicted768 correct; zero confident wrong held-out predictions; calibration exact_in9/exact_out1/no_match_out1/no_match_in0; 2 non-identifiability pair certs all-query-equal with differing supplied edges.
- Lean Stage2: minimal Nat.find op distance, arbitrary observer equivalence and Equiv.Perm role maps; 5 theorems rc0 standard axioms.
- Stage1 doc errata recorded without altering frozen Stage1 bytes; verifier160 tamper; pytest5; prior cascade baseline.

## Surprises
- Guarded truth-table dependency can be completely operationally blocked by a declared base-state slice (gate=0): dependency graph sees edge, operational BFS sees None.
- Dead supplied shortcuts create parametric mismatch growing linearly with n; no finite catalog artifact.
- Holding public hypothesis class fixed and committing before held-out generation gives zero confident wrong held-out predictions; one held-out family matched a candidate but was behaviorally predicted correctly; other was detected out-of-class and fully abstained.

## Open questions
- General all-parameter necessary causal geometry beyond parametric families/catalog and dependence-cone bound.
- Behavioral equivalence and out-of-class detection for arbitrary continuous/parametric hypothesis classes (not finite committed H).
- Exact stochastic/nondeterministic criteria beyond three rational repair chains.
- Physical/quantum/gravity lifts require explicit extra axioms; not claimed here.
