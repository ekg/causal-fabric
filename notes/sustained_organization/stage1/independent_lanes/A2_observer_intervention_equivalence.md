# A2 — Observer and intervention equivalence: signatures, classes, access budgets

Lane: Stage 1, independent lane A2. Formal semantics plus hand-verified exact finite
examples on the 3-cell ring over GF(2). No code, tests, or scans run here. Labels:
`proved-hand`, `conjectural`, `reference (not verified in-lane)`.

## 1. Three levels, kept separate

Boundary in-ports `X`, out-ports `Y`; party assignment `pi` groups ports into parties
(3-ring: `A=(x_0,y_0)`, `B=(x_1,y_1)`, `C=(x_2,y_2)`, local dim 4).

- `D` — descriptions / internal realizations: state space + local factorization (rule, MPO, circuit).
- `O` — abstract boundary objects: operator/relation `T: V_X -> V_Y` modulo a declared gauge `G`.
- `B_Sigma(T)` — behavior under an observer/intervention signature `Sigma`.

Each level is a map out of the finer one: `D --rep--> O --beh_Sigma--> readouts`.
An invariant is a function on `D` factoring through the level where it is claimed:
`D`-fiber-constant = realization invariant; `O`-fiber-constant = boundary invariant;
`B`-fiber-constant = behavioral invariant (weakest, signature-dependent).

## 2. Observer / intervention signature (formal)

`Sigma = (S_set, S_read, E, Lambda)`:

- `S_set subseteq X union Z` — ports the observer may set/intervene on (`do`);
  internal `Z` arises by slicing a factorization `T = T2 T1`.
- `S_read subseteq Y union Z` — ports recorded.
- `E` — ensembles for unset inputs: `{pi_0}` (fixed), `{all product states}`, or
  `{all basis inputs}` (strictest).
- `Lambda` — readout: labeled coordinates, unlabeled multiset, or a coarse property
  (e.g. membership in `Im T`).

Behavior: `B_Sigma(T) = { dist(Lambda(o) | do(X_S = x_S), inputs ~ e) : S subseteq S_set, e in E }`.

Access budget order (`Sigma <= Sigma'` iff more ability, i.e. `S_set <= S_set'`,
`S_read <= S_read'`, `E <= E'`). Monotonicity (immediate from the definition):

`Sigma <= Sigma'  ==>  B_Sigma <= B_Sigma'  ==>  ker(beh_{Sigma'}) subseteq ker(beh_Sigma)`

— a larger budget refines behavioral equivalence.

| name | signature | equivalence |
|---|---|---|
| `Sigma_pass` | `S_set = empty`, fixed `E={pi_0}`, read all `Y` | rung-1 observational |
| `Sigma_marg` | `S_set = empty`, `Lambda`-coarsened readout | coarse statistical |
| `Sigma_cont` | `S_set = X`, arbitrary input, read all `Y` | same controlled map (rung-2/3) |
| `Sigma_int` | `S_set` includes internal `Z` | family `{T_{do(Z=z)}}` |

Equivalence relations: `≡_rep` (same `G`-orbit in `O`), `≡_real` (same boundary `T`, possibly
different `D`), `≡_beh(Sigma)` (same `B_Sigma`). As fibers of the composite maps,
`≡_rep ⊆ ≡_real ⊆ ≡_beh(Sigma)`; the last collapses to equality of `T` only at maximal budget.
Context baselines are instances: minimal contiguous MPO bond dimension is a `D`-level
invariant (flattening rank); clock-free causal-state cost `ceil(log2 max class count)` is a
`D`-level cost of a fixed boundary map; entropy profiles pass to `O` only through spectra.

## 3. Behavior vs realization vs representation (exact separations)

**(a) Same behavior, different realization cost.** `y_i = x_{i+1}` (rule 170, 3-ring)
is realized by 3 wires (0 persistent bits) or by storing the full 3-bit word (3
persistent bits). Same `≡_real` class, different `D`-cost. No behavioral experiment
certifies a storage/wiring lower bound; such bounds must be stated at the `D`-level.

**(b) Same behavior, different representation.** 1-bit transducers `T0: y = x` and
`T1: y = x + 1` over GF(2). Under `Sigma_pass` with uniform `x`, both give `y ~ uniform`,
so `T0 ≡_beh T1` for `pi_0 = uniform`; under `Sigma_cont` with `x = 0`, `y = 0` vs
`y = 1`, so `T0 ≢_beh T1`. Both graph tensors have flattening rank 2
(`|00>+|11>` vs `|01>+|10>`), so Schmidt rank cannot separate them; only an
intervention or a charged output flip can. The distinguishing operation is an output
translation — the operation class the static convention declares free.

**(c) Free output translation is not a local gauge.** Output rotation moves `y`-bits
between parties, so `S notin GL(4)^3`; it therefore merges local-representation classes
with different cut structure (§5, Facts 5–6).

## 4. What survives which equivalence

| quantity | `≡_rep` (`GL(4)^3`) | + free output translation | `≡_real` | `≡_beh(Sigma_pass)` |
|---|---|---|---|---|
| linear operator rank of `T` | no | **yes** | yes | yes |
| invertibility / kernel dim | yes | **yes** | yes | no |
| party-cut flattening rank (bond dim) | yes | **no** (§5) | yes | no |
| entanglement entropy across a cut | yes | **no** (§5) | yes | no |
| multiset of single-output dependencies | yes | yes (up to perm) | yes | no |
| uniform-input output support | yes | yes up to `S(Im T)` | yes | yes (support only) |
| internal memory / wiring cost | no | no | no | no |

Reading: cut flattening rank and cut entropy are `O`-invariants **only relative to a
fixed port labeling**; free output translation destroys them, because translation
moves `y`-bits between parties. This is the precise sense in which a "structure" claim
can be an artifact of the free-operation choice rather than of port bundling.

## 5. Exact finite counterexample (3-ring, GF(2), hand-verified)

`(S x)_i = x_{i+1}` cyclic, `i mod 3`; context conventions give `F_170 = S`,
`F_102 = I + S`, `F_90 = S^2 + S`. Then `S·F_102 = S + S^2 = F_90`, i.e. rule 90 and
rule 102 differ by *exactly one output rotation* `S`. Explicitly
`F_102(x) = (x_0+x_1, x_1+x_2, x_2+x_0)` and `F_90(x) = (x_1+x_2, x_0+x_2, x_0+x_1)`.

1. **Operator rank equal.** Both have kernel `span{111}`, rank 2, and image the
   even-parity code `{y : y_0+y_1+y_2 = 0}`. Rank, kernel dim, image dim, image
   subspace do not separate them.
2. **Uniform-input behavior identical.** Each map has a 2-element kernel, so uniform `x`
   yields uniform `y` on the 4-point even-parity code for both. Under `Sigma_pass`
   (fixed uniform ensemble, read all labeled `y`) they are indistinguishable: the
   rotation is invisible because it preserves the image code.
3. **Marginals fail too.** Every `y_i` is a uniform bit under uniform `x` for both
   rules, so `Sigma_marg` on one labeled coordinate also fails to separate them.
4. **Intervention separates.** With `S_set = X`, `x = 100` gives `F_102(100) = 101`,
   `F_90(100) = 011`. Hence `≡_beh(Sigma_cont)` is strictly finer than
   `≡_beh(Sigma_pass)` on this pair.
5. **`A|BC` flattening rank changes under the rotation.** Row `(x_0,y_0)` of the
   flattening matrix `M[(x_0,y_0),(x_1,y_1,x_2,y_2)]`:
   for `F_102`, support is `{ x_1 = y_0+x_0, x_0 = y_2+x_2, y_1 = x_1+x_2 }`; distinct
   `(x_0,y_0)` give disjoint nonempty supports, all 4 rows nonzero ⇒ **rank 4**.
   For `F_90`, `y_0 = x_1+x_2 = y_1+y_2` is independent of `x_0`, so rows `(0,y_0)` and
   `(1,y_0)` share support; only 2 distinct nonzero rows ⇒ **rank 2**.
   Over Q the rank is exactly 4 vs 2 (modular ranks match as lower bounds). Normalized
   graph-tensor cut entropy is `log2 4 = 2` bits vs `log2 2 = 1` bit. Both rules are
   circulant, so all three single-party cuts agree: cut-rank multisets `{4,4,4}` vs
   `{2,2,2}` (entropy `{2,2,2}` vs `{1,1,1}` bits).
6. **One translation-free class, two bond dimensions.** Declaring output translation
   zero-cost identifies rule 90 with rule 102, while their minimal contiguous MPO bond
   dimensions are 4 and 2. So free output translation is not invariant-preserving for
   that baseline; in a nearest-neighbor causal model the rotation `S` is one layer of
   shift wires — a concrete wiring cost, not a symmetry.
7. **Party relabeling does not rescue a collapse.** After quotienting by ring
   rotations/reflections, `{4,4,4} != {2,2,2}` still separates them: the cut-rank
   multiset is invariant under party relabeling but not under free output translation.
   Any claimed "extensive gap" must state whether its observable is defined before or
   after the translation quotient.

## 6. Findings

- F1 (`proved-hand`, definitional): signature = `(S_set, S_read, E, Lambda)`;
  behavioral equivalence is monotone under budget inclusion and equals operator
  equality only at maximal budget.
- F2 (`proved-hand`): representation, realization, and behavior are three strictly
  distinct quotients; cost claims live at the realization level and no behavioral
  experiment certifies them (§3a).
- F3 (`proved-hand`, 3-ring, GF(2)): rules 90 and 102 differ by one output rotation and
  share operator rank 2, kernel `span{111}`, image, uniform-input output law, and single
  marginals, yet differ on `A|BC` flattening rank (4 vs 2), cut entropy (2 vs 1 bits),
  and basis-input response (`x=100` → `101` vs `011`).
- F4 (`proved-hand`): declaring output translation free merges objects with different
  flattening ranks and cut entropies; operator rank, kernel dim, and uniform-input
  output support survive the quotient, cut flattening rank and cut entropy do not.
- F5 (`proved-hand`): the separation in F3 needs either basis-input intervention
  (`Sigma_cont`) or a fixed port frame; passive single-bit statistics and operator rank
  alone do not see it.

## 7. Surprises

- S1: the operation the calibration treats as free (output translation) changes the
  declared non-decorative baseline (minimal MPO bond dimension), 2 ↔ 4 on the smallest
  ring, because it is party-crossing (`S notin GL(4)^3`).
- S2: operator rank is invariant under output translation while cut flattening rank is
  not; any argument checking only linear rank misses the translation effect.
- S3: passive uniform-input behavior is blind to the rotation only because `S`
  preserves the image code — an accident of `F_102`. For `Im F != S(Im F)`, even
  `Sigma_pass` separates the pair.

## 8. Open questions

- Q1: compute the `AB|C` and `ABC` flattening ranks for both rules (hand count not done
  here); if any cut multiset matches, the translation quotient looks milder than F4.
- Q2: scale per the context protocol (`t = 2^k`, `N = 3t`, `t` steps): does
  `F_90 = S F_102` persist, and is the cut-rank gap bounded per layer (nearest-neighbor
  wiring suggests bounded) or extensive in `t`? Do not infer an exponent from small `t`.
- Q3: find the operational task separating the rules under `Sigma_cont` with the fewest
  interventions, and compare against the cheap baseline (one labeled basis input): if
  one query suffices, this is not an independent predictor.
- Q4: for `Sigma_int`, is the interventional signature of a composed transducer
  determined by those of its factors, or does composition break it?
- Q5: does the representation/realization/behavior split survive for nonlinear Boolean
  CA on this ring, where the linear rank argument of F3 fails and a Myhill–Nerode
  argument on finite functions is needed?

## 9. Prior art (references not re-verified in-lane; for source audit)

Standard background I am confident exists; wording/theorem numbers unverified here:

- Minimal realization, observability: Kalman (1960); Ho & Kalman (1966).
- Behavioral equivalence / state minimization: Myhill–Nerode (1958); Park (1981); Milner.
- Causal-state (ε-machine) quotient: Crutchfield & Young (1989); Crutchfield (1994).
- Observational/interventional/counterfactual hierarchy: Pearl, *Causality* (1995/2000);
  Peters–Janzing–Schölkopf, *Elements of Causal Inference* (2017).
- Local-unitary equivalence of multipartite states: Verstraete et al. (2002) (class
  counts unverified); PEPS/MPO gauge freedom folklore.
- Linear CA over GF(2) surjectivity / Garden of Eden: Hedlund (1969); Amoroso & Patt
  (1972) — check exact statements before citing. Light-cone bounds: Lieb–Robinson (1972).
