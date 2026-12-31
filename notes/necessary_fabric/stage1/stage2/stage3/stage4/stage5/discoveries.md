# Stage 5 Discoveries — Necessary Fabric

## Findings
- Exact noisy-probe plateau: H2 one-probe+repair 1-p=3/4; H3 two-probe Bayes
  1-p=3/4 (agreement-correct plus mixed tie 1/2); H4 three-probe majority 27/32.
  Majority odd p=1/4 success values 3/4,27/32,459/512,3807/4096,124659/131072,
  1012581/1048576,131895783/134217728 tend to1; infinite-horizon supremum
  p=1/4→1, p=1/2→1/2, p=3/4→1, p=0→1. Pre-memory value1; p=1/2 no-memory1/2.
- Exact universal single-shortcut formula d_new(s,v)=min(d_s(v),1+d_t(v)),
  Delta=sum max(0,d_s-1-d_t); exhaustively verified all directed graphs n=2,3,4
  (49544 source-target checks, 197776 vertex checks, 0 violations, max delta2).
  Eccentricity<=2 cap1 follows; structured ring6 6, ring8 12, path6 4, star6 1.
- Symbolic infinite path: every target k reachable in k events; no finite word
  activates all Nat sites; no uniform finite budget; explicit assumptions for
  infinite-site claims.
- All six Stage-4 carried tensions/open questions disposed in dispositions.md.

## Surprises
- H3 does not beat H2 because two probes can agree wrongly (both flipped) and a
  mixed pair is a tie at 1/2, yielding exactly 1-p; three-probe majority is the
  first strict gain (27/32).
- The single-shortcut response formula shows low-diameter cap1 is a corollary of
  geometry (only target can satisfy d_s>1+d_t when eccentricity<=2), while
  eccentricity>2 permits large response.
- At p=1/2 no-memory infinite horizon stays 1/2 despite arbitrary repeated
  probing (uninformative observations), while pre-damage memory remains1.

## Open questions
- General continuous-observation/infinite-horizon POMDP/controller synthesis
  beyond this noisy binary-probe model remains open.
- General infinite-site/unbounded organization theory requires extra
  uniformity/compactness assumptions; symbolic limit only.
- Multi-shortcut/adaptive/dynamic shared-fabric response laws remain open;
  physical/quantum/gravity lifts unclaimed.
- Stage-5 findings redirect Stage 6 toward explicit assumption classification
  and cross-model transfer rather than local certificate counts.
