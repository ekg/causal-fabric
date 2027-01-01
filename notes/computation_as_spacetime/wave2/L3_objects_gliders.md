# L3 — Objects and Gliders (Wave 2)

*Note for `experiments/computation_as_spacetime/wave2/L3_objects_gliders/`.*

## Orientation

Governing question (`DIRECTION.md`): what must a causal fabric possess for
coherent, extended, generative computation? This lane asks whether extended
objects/gliders can be extracted from a **complete** finite Rule-110 spacetime
without supplied object labels, worldlines, slices or coordinates, and where
candidate intrinsic criteria fail or disagree.

Alternatives kept live: object as (i) causally connected substructure, (ii)
automorphism orbit, (iii) bounded periodic causal motif, (iv) interface/boundary
between regular domains (Cook 2004; Hanson & Crutchfield 1997; Hordijk, Shalizi &
Crutchfield 2001), (v) background-relative defect, (vi) fundamentally ambiguous
and interface-relative.  Prior behavior-based work (Rupe & Crutchfield 2018)
extracts coherent structures from local causal states but still relies on
supplied lightcone spatio-temporal templates; our C5 explicitly makes that
dependence an object of study.

What counts as progress: exact criteria on a full spacetime, a collision
interaction, controls, and a boundary result showing which criteria are
background/depth/window/representation-dependent.  Failure: claiming a
canonical object decomposition from one criterion or a single scalar proxy.
No theorem counts or numerical certificates are treated as conceptual
progress.

## Exact construction

Rule 110 standard ordering, ring `N=140`, ether `00010011011111` (space period
14, time period 7, `F(E)=shift_10(E)`).  Scenarios: `pure_ether`; `a_glider`
(ether + seed `0111` at relative offset 12, period `(3,2)`); `collision`
(two offset-2 seeds at positions 58,128); `random` (seed 20270101); `noise`
(ether + 8 random flips, seed 110).  Complete spacetime events `Z_140 x
{0..T-1}`; syntactic radius-1 causal cover edges `(x,t)->(x+d,t+1)`,
`d in {-1,0,1}`.  All numbers are recomputed by `l3_objects_gliders.py`.

## Findings

1. **Causal connectedness is depth-sensitive and non-canonical.** On
   `a_glider`, depth-2 background-relative defects give 240 events in 4 causal
   components (sizes `216,11,8,5`; not connected), depth-3 gives 442 events in
   1 connected component.  At depth 3, 507 of 741 nonempty temporal windows
   (length >= 2) are causally connected: overlapping windows are all valid
   candidate objects, so connectedness supplies no canonical boundary.
2. **Automorphism orbits reflect the global periodic presentation.** On the
   cyclic window, pure ether has 210 label-preserving spacetime translations
   and 14 orbits of size 210; `a_glider` has 10 translations and 420 orbits of
   size 10 (18 wholly defect — the glider is a union of orbits, but the
   background is also 402 orbits); random/noise have only identity, all
   singleton orbits.  Orbits do not select objects, and "object = union of
   orbits" leaves arbitrary invariant unions.
3. **Naive periodic-motif extraction confuses background and glider.** The
   traveling-wave predicate `exists(p,q): F^p(x)=shift_q(x)` holds for pure
   ether `(1,10)` and for the glider `(3,2)`.  Bounded background-relative
   defect width (max 11) isolates the glider, but only relative to the chosen
   ether reference.
4. **Interface and defect are interdefined; local phase is unstable.** With
   coordinate-referenced offset `delta = local residue - (x-10t) mod 14`, pure
   ether has `delta=0` everywhere.  In `a_glider`, adjacent offsets across the
   defect at t=10,20,30 are 2,4,10 and shifted residues occur inside the defect
   halo; defect events match no ether residue.  The causal boundary of the
   depth-2 defect worldtube has 300 events in 34 components.  There is no clean
   two-domain phase partition at this depth.
5. **Background/gauge dependence is explicit (C5).** Defect counts for
   `a_glider`: 240 under ether reference, 5600 (every event) under uniform-0,
   5227 under uniform-1, and 0 under self-reference (using the glider spacetime
   itself as background).  `random` has 2355 under ether; `noise` 1615.
   "Defect" is a supplied-reference notion, and self-reference trivially
   erases all objects.
6. **Interaction and ambiguous decomposition.** In `collision`, time-local
   defect clusters (gap <= 5) are 2 at t=2, 4 at t=10..52 (four emitted
   gliders), 2 at t=55..57 (two merged compounds), and 0 from t=58 on.  The
   spacetime becomes defect-free pure ether from t=58 (annihilation).  The
   full-spacetime depth-2 defect graph has 5 components (four asymptotic tubes
   plus a small satellite fragment), while time-local/windowed decompositions
   give 4 incoming objects, 2 compounds, or 0.  The same complete fabric admits
   all these overlapping decompositions.
7. **Scalar-proxy failure control.** Defect fraction ranks random (2355 events)
   above the glider (240); mean row entropy is ~0.98-0.99 for ether, glider,
   collision, random and noise; the traveling-wave predicate accepts pure
   ether as a glider; temporal activity is comparable across
   ether/glider/noise; defect count vanishes after annihilation despite the
   interaction.  No single scalar separates background, object, interaction
   and noise.

## Unresolved / redirection

The experiment is finite-ring/finite-time and uses syntactic dependence, not
effective/interventional dependence.  Automorphism computation is a translation
subgroup, not the full automorphism group of the finite causal fabric.  The
depth and gap conventions are declared, not derived.  These results redirect
toward resource-bounded, interface-indexed object predicates and away from a
single canonical decomposition or scalar object score.  No physical,
quantum-gravity or agency interpretation is claimed.

## Sources

Cook (2004), Complex Systems 15(1):1-40; Hanson & Crutchfield (1997), Physica D
103:169-189; Hordijk, Shalizi & Crutchfield (2001), Physica D 154:240-258; Rupe
& Crutchfield (2018), arXiv:1801.00515.  Internal orientation:
`notes/computation_as_spacetime/wave1/B1-extended-objects.md`,
`experiments/round11_rule110_catalog`, `experiments/round11_collisions`.
