# L3 — Objects and Gliders in a Complete Rule-110 Spacetime

*Wave 2, Computation as Spacetime laboratory. Self-contained exact finite experiment.*

## Orientation record (per `DIRECTION.md` / `AGENTS.md`)

1. **Conceptual question.** Given a complete causal fabric with no supplied objects,
   worldlines, slices or coordinates, can extended objects (gliders, domains,
   boundaries, defects) be extracted by intrinsic criteria? Which candidate
   criteria are background-, depth-, window- or representation-dependent?
2. **Alternatives tested, not assumed.** (i) object as causally connected
   substructure; (ii) object as automorphism orbit; (iii) object as bounded
   periodic causal motif; (iv) object as interface/boundary between regular
   domains; (v) object as background-relative defect; (vi) objecthood as
   fundamentally ambiguous and observer/interface-relative.
3. **Advance / boundary / failure.** Advance: a complete finite Rule-110
   spacetime with a glider, a collision/annihilation interaction, and
   periodic/random/noise controls, with five criteria implemented and compared
   exactly. Boundary: the criteria disagree; defect sets fragment or merge
   depending on lightcone depth; temporal windows are non-unique; a glider can
   be described as defect, boundary, periodic motif or union of orbits. Failure
   would be installing a supplied object template, background or slicing and
   calling the result intrinsic; the experiment instead measures that
   dependence.
4. **Avoiding proxy progress.** The aim is not counting criteria, events or
   certificates. A scalar-proxy failure table is included to show that no
   single scalar (defect fraction, entropy, activity, naive traveling-wave
   predicate) separates background, glider, noise and interaction.
5. **Unresolved / redirection.** The finite ring and finite time are declared
   specializations; causal connectedness uses syntactic radius-1 dependency
   edges, not effective/interventional dependence. Background-relative defect
   is explicitly a supplied-reference criterion. These findings argue for
   resource-bounded, interface-indexed object predicates rather than a single
   canonical decomposition.

## Files

- `l3_objects_gliders.py` — the entire experiment (pure Python standard library);
  running it writes `results.json`.
- `results.json` — all exact outputs (hashes, counts, criterion tests,
  interaction timeline, ambiguity and scalar-proxy tables).
- `tests/test_wave2_l3_objects_gliders.py` — independent validation of the
  committed `results.json` and key recomputations.
- `notes/computation_as_spacetime/wave2/L3_objects_gliders.md` — research note.

## Rule and scenarios

Rule 110 in standard Wolfram ordering: table indexed by `4*left+2*centre+right`
is `[0,1,1,1,0,1,1,0]`. Ring length `N=140`; background ether is Cook's
14-periodic word `00010011011111` (space period 14, time period 7,
`F(E)=shift_10(E)`). Scenarios:

| scenario | initial condition | purpose |
|---|---|---|
| `pure_ether` | tiled ether | periodic control, no localized defect |
| `a_glider` | ether + seed `0111` at relative offset 12 | localized phase-defect glider |
| `collision` | two offset-2 seeds `0111` at positions 58 and 128 | glider emission, collision, annihilation |
| `random` | deterministic random row (seed 20270101) | noise control |
| `noise` | ether + 8 random bit flips (seed 110) | damage/noise control |

Each scenario is a complete finite spacetime (event set `Z_140 x {0..T-1}`)
with syntactic radius-1 causal cover edges `(x,t) -> (x+d,t+1)`,
`d in {-1,0,1}`. Time and space are presentation/ring specializations only.

## Candidate criteria and exact findings

- **C1 causal connectedness.** At depth 2 the `a_glider` background-relative
  defect set has 240 events in 4 causal components (sizes `[216, 11, 8, 5]`),
  so it is *not* causally connected; at depth 3 it has 442 events in 1
  connected component. Temporal-window ambiguity: at depth 3, 507 of 741
  nonempty windows of length >= 2 are causally connected. Connectedness alone
  yields many overlapping candidate objects and no canonical boundary.
- **C2 automorphism orbits.** Label-preserving spacetime translations of the
  declared cyclic window: pure ether has 210 automorphisms and 14 orbits of
  size 210; `a_glider` has 10 automorphisms and 420 orbits of size 10
  (18 orbits wholly defect, i.e. the defect is a union of orbits, but so is
  the background); random/noise have only the identity (all singleton orbits).
  Orbits reflect the global periodic presentation; they do not extract a
  canonical object.
- **C3 periodic causal motif.** The naive traveling-wave predicate
  `exists(p,q): F^p(x)=shift_q(x)` holds for pure ether `(1,10)` *and* for the
  glider `(3,2)`, so it does not distinguish an object from its background.
  Adding a bounded background-relative defect width (max 11 cells at depth 2)
  isolates the glider; collision/random/noise have no such bounded periodic
  motif. The width bound is defined only relative to a chosen background.
- **C4 interface/boundary.** On pure ether the coordinate-referenced ether
  offset `delta = r - (x-10t) mod 14` is 0 everywhere. In the glider spacetime
  most nondefect events remain at delta 0, but the adjacent offset across the
  defect varies with time (2, 4, 10 at `t=10,20,30`) and shifted residues
  appear inside the defect halo; phase is undefined on defect events. Thus
  local background phase does not give a clean two-domain partition at depth 2,
  and the causal boundary of the depth-2 defect worldtube is 300 events in 34
  components. Interface and defect are interdefined.
- **C5 background-relative defect.** Exact defect-event counts under supplied
  references: pure ether 0 under all consistent ether references (and under
  self-reference); `a_glider` has 240 (ether reference), but 5600 (every event)
  under uniform-0 and 5227 under uniform-1 references, and 0 under self-reference
  (the glider spacetime itself as background). `random` has 2355 under ether;
  `noise` 1615. These values are stored in `results.json` under
  `criteria_tests.C5_background_relative_defect`. Reference choice changes
  whether a localized object exists.

## Interaction witness

In `collision`, the number of time-local defect clusters (spatial gap <= 5) is
2 at `t=2`, 4 at `t=10..52` (four emitted gliders), 2 at `t=55..57` (two
merged compound interactions), and 0 from `t=58` onward. The spacetime is
defect-free pure ether from `t=58`, proving annihilation to background. The
full-spacetime depth-2 defect graph has 5 causal components (four asymptotic
tubes plus one small satellite fragment), while time-local and windowed
decompositions give 4 incoming objects, 2 compounds, or 0 — no canonical
partition.

## Scalar-proxy failure control

`results.json` contains the exact table and witnesses: defect fraction ranks
random (2355 events, fraction high) above the glider (240); mean row entropy is
nearly identical for pure ether, glider, collision, random and noise
(~0.98-0.99); the naive traveling-wave predicate accepts pure ether as a
glider; temporal activity is comparable across ether/glider/noise; and a
defect count becomes 0 after annihilation although the interaction occurred.

## Limitations

Finite ring/time specializations; syntactic not effective causal dependence;
supplied ether reference for defects; translation-only automorphism subgroup;
depth/gap conventions declared; no claim of canonical glider labels or
exhaustiveness of criteria. No physical/quantum-gravity interpretation.

## Primary sources checked

- Cook, M. (2004). *Universality in Elementary Cellular Automata*. Complex
  Systems 15(1):1-40 (ether period 14, gliders, width mod 14).
- Hanson, J. E. and Crutchfield, J. P. (1997). *Computational mechanics of
  cellular automata: An example*. Physica D 103:169-189 (regular domains,
  particles as domain boundaries).
- Hordijk, W., Shalizi, C. R. and Crutchfield, J. P. (2001). *Upper bound on
  the products of particle interactions in cellular automata*. Physica D
  154:240-258 (particles relative to domains).
- Rupe, M. and Crutchfield, J. P. (2018). *Local causal states and discrete
  coherent structures*. arXiv:1801.00515 (local causal states, broken-symmetry
  coherent structures).
- Internal prior orientation: `notes/computation_as_spacetime/wave1/B1-extended-objects.md`;
  `experiments/round11_rule110_catalog` and `experiments/round11_collisions`
  (all numbers in this experiment recomputed independently).

## Run and validate

```bash
cd experiments/computation_as_spacetime/wave2/L3_objects_gliders
python3 l3_objects_gliders.py
python3 -m pytest ../../../../tests/test_wave2_l3_objects_gliders.py -q
```
