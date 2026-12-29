# D3. Geometric order vs. low-diameter networks for sustained organization

Status: independent lane Stage 1; no code executed. Proposes exact finite experiments and invariants only.
Labels: proved / standard (source audit pending) / numerically supported / conjectural. Graph statements concern a port-labelled graph
whose edges are one time step; no free output translation is assumed (Q3).

## 1. Question and scope

Contested inference: "a network communicating globally in O(log n) rounds has no spatial dimension", and its converse "spatial order forces
slow communication". Both are false. Sharper question: which exact finite invariants separate geometrically ordered networks from low-diameter
expanders / random / small-world networks for *sustained organization*, and which are about dimension rather than communication speed?
Out of scope: free static conversions, tensor ranks, energy prices. Graph-level facts only; transducer ties appear where they change the task.

## 2. Definitions

Spatial dimension is three distinct notions, never conflated:
- (D1) growth/isoperimetric: over a window s in [s_0,s_1], beta(s):=min_{|S|=s}|partial S| ~ s^{1-1/d} (equivalently |B_r| ~ r^d).
- (D2) spectral: d_s from exact return probabilities p_t(v,v) ~ t^{-d_s/2} in a window t_0 <= t <= t_1 below mixing.
- (D3) metric/embedding: bounded-distortion embedding into Z^d, or a local frame with Gromov-hyperbolic coarse structure.
A single finite graph has no intrinsic coarse dimension (all finite graphs are coarsely equivalent): dimension claims need a uniform family,
an explicit scale window, and an estimator. [proved, elementary]
Families (bounded degree d; n in {64,128,256} unless noted; seeds recorded):
- Geometric: torus G2=Z_m x Z_m (d=4); torus G3=Z_m^3 (d=6, m=4, n=64); hyperbolic tiling patch GH={p,q}, q>=5, radius R, n~e^{cR};
  cycle x expander product GP=C_m x H_k.
- Low-diameter / non-geometric: random 4-regular ER4 and 6-regular ER6 (configuration model); Watts-Strogatz ring WS_p (p=0 equals G2);
  two random regular graphs joined by one edge EB; hypercube Q6 (d=6, n=64, the mod-2 torus, so its (D1) grows as log n).
Sustained organization: three operational versions, exact finite measures:
- (S1) local repair: target x*, perturbation supported in B_r(v), rule returns to x* within T rounds. Exact costs: cone work W(r)=|B_r(v)|
  node activations; minimum-weight repair (coset weight) for GF(2)-linear rules.
- (S2) global coordination: anonymous synchronous LOCAL model, every node outputs a function of all inputs. Parity/agreement rounds = radius(G).
- (S3) protected memory: fixed points, cycles, basins under majority dynamics, exact by 2^n enumeration for n in {16,20,24}.
Fast communication := small radius/diameter and small exact mixing time. It is not (D1).

## 3. Invariants, exact arithmetic, non-measures

- beta(s), and sigma_bal over n/3 <= |S| <= n/2: exact integer for s<=4 exhaustive; larger s by certified explicit upper cuts and Cheeger
  lower bounds. Measures the boundary-port size of a region-as-transducer summary.
- Cheeger certificate: h >= lambda2/2, with rational interval [a,b] for second adjacency eigenvalue mu2 via a Sturm sequence of the integer
  characteristic polynomial; d-regular implies h >= (1-mu2/d)/2, so every balanced S has |partial S| >= h*n/3. [proved, exact Q arithmetic]
- Exact walk counts W_t=tr(A^t) in Z -> exact rational p_t=W_t/(n d^t) and mixing bound. Speed, not dimension; no floating SVD here.
- tau=det(integer Kirchhoff minor), exact rational effective resistances: connectivity/redundancy, insensitive to dimension.
- Causal depth: light-cone support |supp(A^t e_v)| over GF(2) for x->Ax mod 2 (bitsets); t_1/2=min{t:|supp|>=n/2}; Krylov rank
  r_T=dim span{A^t e_v: t<=T} over GF(2).
- Cut-rank baseline (never replaced by a decorative metric): exact GF(2) rank of the crossing coupling across a partition; separator size is a proxy.

## 4. Exact finite experiments

E1 Separator profile for G2, G3, ER4, ER6, WS_{1/16}, WS_{1/8}, WS_{1/2}, EB, GP: exact beta(s) s<=4 exhaustive; exact MILP or
branch-and-bound with gap for s in {n/8,n/4,n/3}; rational Cheeger lower bound; explicit upper cuts. Prediction: G2 gives |partial S|=2*sqrt(n) at
|S|=n/2; ER4 gives sigma_bal >= h*n/3 with h bounded away from 0; EB gives sigma_bal=1; GP cycle cut <=2k and expander cut Omega(k).
E2 Speed vs dimension at matched n,d (G2 vs ER4 vs WS_p, n=256,d=4): exact BFS radius/diameter; exact W_t t=1..20; d_s-hat by log-log fit
over windows [1,T],[T,2T],[2T,4T]. Expected: d_s-hat window-dependent for ER4 (C5), stable near 1 on G2 only for t << m^2.
E3 Causal depth under x->Ax mod 2: exact |supp(A^t e_v)| to saturation, t_1/2, t_full, Krylov rank r_T and its saturation step.
Prediction: t_1/2(G2)=Theta(sqrt(n)) with |supp| <= 1+2t(t+1); t_1/2(ER4)=O(log n); r_T saturates for both (not a discriminator).
E4 Repair cost. (a) Linear rule: e_v repaired to the fixed subspace in T rounds iff exists u with A^T(e_v+u) in ker(A-I); exact
min wt(u) = coset-leader distance to that kernel: exhaustive n<=20, meet-in-the-middle n=24/32, exact only there; n>=64 reports GF(2) repair rank and
exact W(T)=|B_T|. (b) S1 at T=r: exact W(r)=|B_r(v)|; G2 <= 1+2r(r+1); ER4 = 1+4*(3^r-1)/2 for r <= girth/2 (girth >= 2 log_3 n typically);
t_sat=min{t:W(t)=n} is O(log n) for ER4 and Theta(sqrt(n)) for G2.
E5 Coordination rounds (S2), deterministic anonymous LOCAL, unbounded messages: (a) parity of all bits, (b) agreement, (c) r-local repair,
(d) single-node detection of a defect at distance r. Exact rounds for (a),(b) = radius(G) (flooding; lower from farthest node); radius is m for
G2 and O(log n) for ER4; work n*|B_r| for (c),(d).
E6 Majority dynamics (S3), n in {16,20,24} (G2: 4x4,4x5,4x6; ER4 seeded; WS_{1/8}, WS_{1/2}): full 2^n enumeration of fixed points, cycle
counts/lengths, basin fraction of nominal pattern; exact integers. Conjectural: G2 has spatially extended attractors and non-negligible extended basins;
ER4 has only trivial/few attractors.
E7 Controls: every invariant reported at matched (n,d) and spectral-gap bracket; strong baselines (i) radius for S2, (ii) exact cut rank for
transducer ports, (iii) exact W(T) for S1; no scalar complexity ranking.
E8 Hybrid stress test: signature (beta, sigma_bal, radius, t_sat, W, cut rank) on GP, GH, Q6, EB, G2+hub; checks the separation does not
collapse to "radius vs separator" (C2/C6) and marks what needs a two-axis description.

## 5. Counterexamples to dimension inference

C1 EB (two expanders + one edge): diameter <= 2D+1 = O(log n), balanced edge separator 1. [proved] Low diameter and small balanced separator
coexist with no spatial dimension; neither alone identifies dimension.
C2 GH (hyperbolic tiling patch): 2D local structure, uniform cone types, boundary at infinity, Gromov-hyperbolic metric, yet exponential growth,
diameter 2R = O(log n), Cheeger constant Omega(1), balanced separator Omega(n) (a half is a constant-width shell with linear boundary). [standard,
source audit pending] Every low-diameter and every expander symptom holds inside a geometric lattice.
C3 G2 + universal hub: diameter 3, average distance <= 2, balanced vertex separator <= 1+2*sqrt(n), 2D local structure away from the hub
unchanged. [proved] All diameter statistics look expander-like; separator statistics stay geometric.
C4 WS_p: p=0 is 1D geometric; p fixed with n growing gives diameter Theta(log n) while balls below the crossover radius stay 1D. Small-radius (D1)
says "1", large-scale (D1)/(D2) says "infinite": inferred dimension depends on window and p, not on local geometry. [standard, audit pending]
C5 ER4 return probability: p_t = W_t/(n 4^t) = 1/n + O(mu2^t); a log-log fit on a window below mixing yields apparent power-law decay arbitrarily far
from 1/n, with fitted d_s growing without bound as the window approaches the O(log n) mixing cutoff. [proved from spectral expansion] Exact W_t in Z
is the only certificate.
C6 GP = C_m x H_k (m=log n, k=n/log n): diameter <= m/2+diam(H) = O(log n); cycle-cut 2k = o(n); expander-cut Omega(k). Dimension is a tuple
per factor: no single scalar and no single separator number summarizes the graph. [proved bounds; standard diameter bound]
C7 Sierpinski gasket: box-counting dimension log3/log2 = 1.585 vs spectral dimension 2log3/log5 = 1.365 disagree for one canonical fractal.
[standard; verify in source lane]
C8 Local indistinguishability: any two 4-regular girth>=5 graphs have identical |B_r| for r<=2; the radius-2 ball in ER4 is a 3-ary tree. [proved]
Dimension is large-scale; no finite local statistic certifies it.

## 6. Boundary ports, transducers, port-bundling

- Region-as-transducer boundary = cut. Geometric balanced region: |partial S| = O(n^{(d-1)/d}); expander balanced region: Omega(n). A halving is
  small for geometric networks and full-size for expanders; the exact cut-rank baseline formalizes this (separator size is only a proxy).
- Consequence: in an expander every perturbation saturates the graph in O(log n) rounds (E4 t_sat), so a protected pattern must be globally encoded
  (distance Omega(log n)) and repaired by nonlocal decoding; in a geometric family the radius-r cone has polynomial volume and repair stays local.
  Both follow from the same two exact numbers: radius (rounds) and W(r)=|B_r| (work).
- Port-bundling objection: labelled ports fix which pairs interact in one step; relabelling expander edges changes neither h nor W(r), but free output
  translation (context, open target) changes which pairs are "near", so repair-round claims hold only in the fixed one-step-per-edge convention; E3/E4 are
  returned parametrized for the frame/wiring ablation lane.

## 7. Findings

F1 [proved] Diameter/radius, balanced separator, fixed-radius ball growth, and spectral gap are pairwise independent as dimension identifiers
(C1-C3, C6, C8); no single scalar dimension is identifiable from any one of them.
F2 [proved] Speed limit: a defect at v cannot affect any node outside B_T(v) within T rounds. Hence (a) tasks depending on all inputs need
>= radius(G) rounds (S2), and (b) any T-round local repair touches at most W(T)=|B_T(v)| nodes. Round cost and local work are the same BFS
displacement seen from opposite directions: the exact trade-off.
F3 [proved] At matched n,d under x->Ax mod 2: t_sat(ER4)=O(log n) vs t_sat(G2)=Theta(sqrt(n)), i.e. exponential-vs-polynomial cone work for local
repair and simultaneously an exponential advantage of ER4 in S2 rounds.
F4 [conjectural, tested by E6] Majority dynamics n in {16,20,24}: geometric families have non-trivial extended attractors and larger extended
basin fractions than expander families at the same n,d; refutation removes the finite-size witness for "geometric favors sustained organization".
F5 [proved, standard] Isoperimetric profile alone cannot separate GH from an expander (both beta(s)=Theta(s) at large s); separation needs more
than the profile (C2): explicit local frames / finite cone types / Gromov-hyperbolicity, or the full cut-rank profile across partitions.
F6 [proved, elementary] Any "this network has dimension d" claim must name family, scale window, estimator; otherwise undecidable on one finite
object, and C4/C5 give explicit procedures making almost any network report almost any d.

## 8. Surprises

S1. The inference failure is not a small-n artifact: on expanders the spectral-dimension estimator can be pushed to any value by extending the window
toward the cutoff, while exact W_t and exact radius are unambiguous. Exact integers are the trustworthy layer, not fitted exponents.
S2. Geometry and expansion are not opposites: negative curvature (C2) puts fast global communication inside a genuine geometric lattice. The real
contrast is isoperimetric-profile shape across scales plus availability of a consistent local frame.
S3. The pair (radius, |B_T|) yields opposite winners: expanders dominate global coordination rounds exponentially; geometric networks dominate
localized repair work exponentially in defect radius. No dominance point exists, so no single scalar may rank families for sustained organization.
S4. One universal shortcut (C3, torus + hub) destroys every diameter-based discriminator at O(1) edge cost while preserving separator and 2D
local structure; the WS_p crossover (C4) is the same phenomenon tuned continuously.
S5. Large-set and small-set isoperimetry point opposite ways inside one profile: small S in an expander have boundary linear in |S| (poor defect
localization), balanced S have boundary Omega(n) (no cheap partition). Both are readings of one beta(s).

## 9. Open questions

Q1. Is there a port-labelled transducer invariant separating families at matched n, d and radius bracket beyond (beta, radius, W) - e.g. exact GF(2)
cut-rank profile over balanced partitions, or min over 3-part partitions of max cut rank? Exact n<=24; bounds n<=256.
Q2. For nonlinear rules, can majority-like dynamics protect a localized pattern on a random regular graph despite O(log n) cone saturation, or is
bounded-work local repair strictly impossible in expander families? E6 settles n<=24; no theorem known to this lane.
Q3. Does the radius-vs-work trade-off survive optimization over output translations and port bundling, i.e. under the concrete nearest-neighbor
wiring model of the context's first open target? Free translation may neutralize the repair-round half; the frame/wiring lane must re-run E3/E4 first.
Q4. Is there a finite family of exact integer ratios (ball growth, separator, cut rank) with a uniform sign criterion deciding whether a bounded-
degree family has spatial dimension over a declared window, or is the window requirement irreducible?
Q5. Does the ring-of-three / t=2^k calibration show the same radius-vs-cone trade-off wired geometrically (nearest-neighbor ring) vs as an
expander (all-to-all or random rewiring)? Proposed cross-lane check; no work here.

## 10. Operational use

Partition a simulator: use the exact cut-rank minimum over partitions, predicted by beta(s) but certified by rank. Retain state: global code state
in expanders, local boundary state up to the separator in geometric families. Sensor placement: near-irrelevant for rounds in expanders (symmetry),
chosen to keep the cone small in geometric families. Always compare against the exact baselines of Section 3, never a fitted dimension.
