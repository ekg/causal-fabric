# Stage 10 Approach

`closure.py` computes all Stage10 results from raw definitions; `verifier.py` independently recomputes every cap/Pareto/controlled/ring-k2/nondet/audit result and semantic SVG metadata without Stage10 generator/core/visualize imports:
- Cap/Pareto: direct binomial sum vs closed odd formula m0..30, display t1..13; family K,m,L,D, weights and all-subset Pareto check m1..6.
- Controlled: exact Fraction Gaussian solve restricted B, harmonic/path/bottom-SCC certs over enumerated deterministic stationary policies; minimal 2-state trap determinant/harmonic; computed minimality check.
- Nondeterministic: n2 exhaustive; n3 DFA S3 quotient canonical enumeration and pair BFS; exhaustive n3 NFA quotient enumeration of all 941,192 machines into 32,850 minimized behavior classes, depth6/depth7 output-mask signature partitions showing exact max7; explicit witness BFS/all shorter words; arbitrary-n chain growth rows.
- Ring k2: enumeration all 192 rule/schedule combos local invariant membership, concrete degenerate-row witness.
- Audit: 30-row refined typing with concrete per-row witness payloads from preserved Stage8/9 condition artifacts (verified by cascade) and computed minimality exclusions from Stage10 raw definitions; Lean proves cap closed form, Pareto monotonic family, exhaustive k2, controlled/harmonic cert, n3 witnesses, growth family bound, audit kinds and minimality witnesses.
