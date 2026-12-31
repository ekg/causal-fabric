# Stage 5 discoveries — Necessary Fabric

## Findings

- Noisy-probe plateau resolved exactly: H2 one-probe+repair success 1-p=3/4;
  H3 two-probe Bayesian decision = (1-p)^2 + p(1-p) = 1-p = 3/4 (both-wrong
  agreement causes error; mixed pair is 1/2 tie); H4 three-probe majority
  27/32. Majority odd-probe values at p=1/4: 3/4, 27/32, 459/512, 3807/4096,
  124659/131072, 1012581/1048576, 131895783/134217728 tending to1.
- Infinite-horizon noisy-probe values: p=1/4->1, p=3/4->1, p=0->1, and p=1/2
  exactly1/2 because fair-bit observations carry no class information.
  Pre-damage observation memory gives value1 for all p; p=1/2 no-memory
  limit1/2 vs pre-memory1.
- Exact single-shortcut identity: d_new(s,v)=min(d(s,v),1+d(t,v)) and
  Delta=sum max(0,d(s,v)-1-d(t,v)); algebraic proof and exhaustive all directed
  graphs n=2,3,4 (49544 source-target checks, 197776 vertex-distance checks,
  0 violations, max delta2). Source eccentricity<=2 cap1 is a corollary;
  structured ring6 delta6, ring8 delta12, path6 delta4, star6 delta1.
- Symbolic infinite-path limit: line repair cost n-1 for n=1..14; infinite
  path sites Nat has every target k reachable in k events, no finite word can
  activate all Nat sites, and no uniform finite repair budget. Explicit
  finite-site/bounded-target/uniformity/compactness assumptions required.
- All six Stage-4 carried tensions/open questions disposed in
  `notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/dispositions.md`.

## Surprises

- H3 does not exceed H2 because two probes can agree wrongly (both flipped) and
  mixed observations are a tie at 1/2, yielding exactly 1-p; three-probe
  majority is the first strict gain (27/32).
- The single-shortcut response formula explains low-diameter cap1 as geometric
  corollary while arbitrary eccentricity permits large reductions (ring8=12).
- At uninformative p=1/2 no-memory probing never improves beyond1/2 even with
  arbitrary horizon, while pre-damage memory stays1.

## Open questions

- Continuous-observation/infinite-horizon general POMDP/controller synthesis
  beyond the noisy binary-probe family remains open/scoped.
- General infinite-site/unbounded organization theory requires extra
  uniformity/compactness assumptions; symbolic infinite path only.
- Multi-shortcut/adaptive/dynamic shared-fabric response laws remain open;
  all physical/quantum/gravity/agency/selection lifts remain unclaimed.
- Stage-5 findings redirect Stage 6 toward explicit assumption/condition
  classification and cross-model transfer rather than local certificate counts.
