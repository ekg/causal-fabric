# Stage 4 Discoveries — Necessary Fabric

## Findings
- Exact finite-horizon rational POMDP belief-DP for noisy active probing:
  deterministic probe reaches restoration probability1 by H2; noisy p=1/4
  gives 3/4 at H2/H3 and 27/32 at H4; p=1/2 remains1/2; pre-damage observation
  memory gives probability1 at H2/H3/H4 vs no-memory 3/4,3/4,27/32.
- Finite line worlds n=2..12 require exactly n-1 repair events; for every finite
  budget B, n=B+2 requires B+1>B, so per-n recoverability does not imply a
  uniform finite repair budget across unbounded site families.
- Bounded-eccentricity response law: source eccentricity<=2 + one shortcut
  decreases source distance sum by at most1; exhaustive all directed graphs
  n=2,3,4 (8292 ecc<=2 source cases, 24772 checks, 0 violations, max1);
  eccentricity>2 counterexamples ring6 6, ring8 12, path6 4.
- Lean bounded-counter observation-depth theorems formalized (standard axioms):
  W_{B+1}/W_{B+2} identical at_bound traces <=B; length B+1 separates them.
- All six Stage-3 carried tensions/open questions disposed in dispositions.md.

## Surprises
- Noisy probing with p=1/4 does not improve at H3 beyond H2 (3/4) but improves
  at H4 (27/32); optimal finite-horizon policy value is horizon-sensitive.
- Pre-damage observation memory strictly dominates finite post-damage probing
  under p=1/4 (value1 vs below1 at H2-4).
- A single shortcut obeys exact cap-1 law for source eccentricity<=2 yet
  reaches delta12 on ring8 eccentricity7, showing low-diameter saturation is a
  structural regime, not merely small-n empirical behavior.

## Open questions
- Infinite-horizon/continuous-observation adaptive stochastic controller theory
  remains open; finite-horizon rational belief-DP only.
- Infinite-site/unbounded organization and resource theory needs explicit
  uniformity/compactness assumptions; line budget grows without uniform bound.
- General universal shared-fabric response laws beyond eccentricity<=2 remain
  open; all physical/quantum/gravity lifts remain unclaimed.
- Stage-4 findings redirect Stage 5 toward explicit assumption/condition
  classifications and cross-model transfer rather than local certificate counts.
