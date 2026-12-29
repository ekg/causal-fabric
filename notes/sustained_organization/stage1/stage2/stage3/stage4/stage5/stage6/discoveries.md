# Stage 6 Discoveries

## Findings
- Exact 256-mask restoration: restoring masks `[0,1,2,4,64,128]` (0 vacuous) and 250 concrete failure certificates; nonempty restoration iff singleton monotone rule. Composition closure and monotone-only conditions fail (mask 3).
- General-k singleton probe: const0/const1/self uniform up to k=5; self_and_parity refuted at k=5 (ring generative true vs complete false); self_or_parity restoring k=2..5, k>=6 open.
- All 50,625 four-state kernels: five support-based properties invariant between uniform and weighted positive weights (0 differences); role_replaceability differs on 636 graphs (735 vs 99). Exact rational hitting 303,750 values n=1..3; code9 rows[10,1,1,1] separates threshold 1/2 (1/2 vs 1/3).
- Full nonempty-subset async schedules: 130,432 systems, 18 points, failure counts 120/120/75/120/93/93, 6 restrictions all counterexample; full support upward closed, single-site not; round-robin fairness separation; relation 50,625 counts 2025/6525/14400/43200/4864/735; Stage-5 labels canonicalized with witnesses preserved.
- Decision-tree exact frontiers B1=6/B2=47, gap0; adaptive dominates sequential (B2 scalar 47/16 vs 19/2); Bayes min budget19. Adaptive6: 40 cases up to n=12, 5 policies, zero in-class wrong; parity partial control hides distinction, all-actions reveals; multi-gate min repairs2.

## Surprises
- The k=5 self_and_parity profile splits by topology (ring generative true, complete false), so a monotone singleton rule that restores monotonicity over k<=4 does not generalize to all k.
- Five qualitative stochastic properties are completely support-determined, but probability-preserving role symmetry flips on 636 support graphs solely from positive weight values.
- Full async subset family has all six restriction conditions failing every property, while round-robin site-fairness still changes property profiles versus full async behavior.

## Open questions
- General-k characterization for self_or_parity remaining monotone rules beyond k=5 and full arbitrary-k monotonicity restoration for general rule libraries.
- General structural classification of arbitrary-size async relations beyond row-determined invariance; which relations are realizable by bounded local-rule systems.
- Quantitative hitting thresholds for arbitrary n and general finite state spaces beyond the exact 4-state n<=3 enumeration; exact rational strategy optimization beyond horizons B=2 and more general query alphabets.
- State-dependent partial control beyond the parity pattern and explicit multi-gate certificate; general identifiability/intervention criteria for n up to arbitrary size.
