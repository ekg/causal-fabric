# C3 — Fresh foundations 2: sustained organization from first principles

Lane: independent fresh investigator (Stage 1). No repository files were read and no computations
were run for this note. Claims are labeled per canonical context conventions: arithmetic/
definitional, conjectural, or numerical-later. Nothing here is "proved" beyond what the context
fixes as convention.

## 1. Primitive objects, rebuilt from scratch

### 1.1 World, ports, retained relation

A *world* is a finite region of spacetime with finite boundary port set `P`; each port carries a
local space `X_p` (Boolean for GF(2) dynamics, C^d for amplitudes). Forget the interior; retain one
object: a relation `R_W ⊆ ∏_{p∈P} X_p` (Boolean) or a tensor `T_W ∈ ⊗_{p∈P} C^{d_p}` (amplitudes).

Two calibration spellings must not be mixed: the 3-cell ring with parties grouping `(x_i, y_i)`
has local dimension 4 per party (boundary tensor in `C^4 ⊗ C^4 ⊗ C^4`, a 64-dimensional tensor
space), while the same graph tensor `T_F` at port level has 6 binary ports. The allowed local
group differs between them, so both spellings must be tracked.

### 1.2 Distinction

Three conflated notions; keep them apart:

- **Cut distinction.** For a bipartition `S | P\S`, the flattening matrix `M_S(T)` (rows `X_S`,
  columns `X_{P\S}`) has rank `r_S`; `r_S ≥ 2` means the boundary does not split into independent
  subsystems at that cut. Report exact rank over Q, GF(2) rank for Boolean dynamics, modular rank
  as a lower bound on rational rank, or numerical SVD (never a certificate by default).
- **Multipartite-only distinction.** The multiset profile `{r_S}` equals a cheaper baseline's, yet
  the tensor is not locally equivalent to that baseline — the formal carrier of "multipartite
  dependence matters even when every cut looks identical".
- **Observable distinction.** Two input classes yield different output sets (past/future split);
  coarser than cut rank, so derive it from cut rank rather than defining it separately.

Conjectural: the cut-rank profile is necessary but not sufficient to separate local orbits
(GHZ/W pattern at `d = 2`). For the 3-cell ring at local dimension 4, completeness on 0/1 graph
tensors is open (Q1).

### 1.3 Transformation

Allowed operations must be declared before a distinction counts as structural. Four layers stay
separate: (1) static local invertible maps `A ∈ ⊕_i GL(d_i)` on parties or on ports, output
translation zero cost here; (2) nearest-neighbor causal realization, wiring/translation explicitly
charged; (3) observer access separately to past and future; (4) classical probability/entropy
profiles versus tensor amplitudes.

**Key structural point (arithmetic/definitional).** A non-unitary local invertible map does not
preserve von Neumann entropy of a reduced state, so an entropy-profile definition of organization
is a function of the chosen representative, not an invariant of the static orbit. Under the
allowed group `GL(4)^3` on bundled parties, entropy labels orbits at best under the unitary
subgroup, which is not the allowed group. Use ranks/support/orbit membership for static
structure; use entropy only where the allowed group is explicitly unitary.

### 1.4 Composition

Composition glues ports: identify matched ports of `W_1`, `W_2` and take the boundary relation/
tensor on remaining free ports (Boolean: relational join then projection; tensor: contraction).
Cost exists only after a locality metric is fixed: on an open chain the flattening rank across a
cut is the exact minimal contiguous MPO bond dimension; crossing count under a port-order
permutation is a nearest-neighbor cost stated separately. "Free" is always relative to layer (1.3).

### 1.5 Sustained organization (definition proposal, not a result)

Fix a translation discipline: what plumbing may move across time slices at zero cost.

- A *world sequence* is `T_0, ..., T_k`, each step a composition with a transition world across a
  time-slice cut.
- A distinction `D` (cut rank above baseline, or nontrivial orbit class) is *sustained on `[0,k]`*
  iff every slice carries it and the time-cut flattening rank stays above baseline.
- *Non-triviality*: the slice-wise local bases needed to keep `D` canonical are not equivalent to
  one constant port permutation (a pure wiring translation, which the rule 170 candidate resembles).
- *Sustained organization*: a sustained, non-trivial distinction plus the declared translation
  discipline under which non-triviality was tested.

This is deliberately operational: free versus charged translation can change the verdict, which is
the intended subject of the context's first open target, not a defect.

## 2. Exact small-world classification (proposal)

Classify 3-cell ring boundary tensors by the tuple: (1) port type and local dimensions (party
`d = 4` vs port-level binary); (2) support — for Boolean the input→output incidence graph of
`R_F`, for amplitudes the nonzero-entry support; (3) exact ranks `r_S` for every bipartition,
labeled exact/modular/numerical; (4) orbit under the *named* allowed group (`GL(4)^3` bundled vs
the port-level subgroup is a different classification; never compare across them silently).

Proposed strata (definitional; membership for specific rules conjectural until computed):

- **Class 0 — product/trivial.** All `r_S = 1`.
- **Class I — wiring.** Locally equivalent to a port permutation; rule 170 (`y_i = x_{i+1}`) is
  the candidate. A negative case for organization: wiring is free in static conversion and must be
  charged in the causal model.
- **Class II — one-cut-detectable dependence.** Some unbalanced cut has `r_S ≥ 2`, separated from
  wiring by the rank profile.
- **Class III — cut-uniform, orbit-nontrivial.** Every equal-size cut sits at the same minimal
  rank baseline (e.g. `r_S = 2` by symmetry), yet the orbit is outside Classes 0–II (GHZ-like
  global-only dependence).
- **Class IV — direction-dependent multipartite dependence.** Cut profile as in Class III, but the
  dependence is not a product of pairwise dependences; separated from III by support/incidence
  structure or a higher-order interaction witness (open, Q1).

**Exact small-world**: the minimal instance (fewest ports, then fewest violating cuts, then fewest
nonzero entries, then smallest arithmetic) in Class III or IV surviving both filters:
(F-bundling) the distinction is not destroyed by regrouping `(x_i, y_i)` into bundled parties;
(F-translation) the label survives recomputation after output translation is freed, and again
after it is charged. A distinction failing F-bundling gets the honest label "port-bundling
artifact" — the context's strongest objection, given a predicate.

## 3. Negative cases (must NOT be labeled small-world)

- **N1. Pure shift / injective wiring** (rule 170 family): each input assignment maps to exactly
  one output assignment; locally a port permutation.
- **N2. Any local image of a product tensor** (Class 0), regardless of which numeric scalar looks
  large.
- **N3. Bundling artifacts**: Class III/IV appearance that disappears when `(x_i, y_i)` are
  regrouped as physical ports force.
- **N4. Scalar-favored tensors**: singled out only because an entropy/weight metric prefers them;
  never rank rules by a vague scalar called complexity.
- **N5. Numerical-only candidates**: one SVD at one tolerance, no sweep, no exact rational/modular
  certificate.
- **N6. Cross-ring conflations**: a GF(2) relation and a C-amplitude tensor with the same support
  are different objects; membership must name the ring.

## 4. Critique of common definitions

1. **Entropy-profile definitions** are not orbit invariants under non-unitary local invertible maps
   (1.3); they silently assume a unitary group that contradicts the static free-operation layer.
2. **Degree/connectivity/scalar summaries** of the dependency graph cannot separate Classes III/IV
   and are not minimal on 0/1 graph tensors.
3. **"Persistent correlation" without a non-triviality clause** admits pure translation (N1) as
   sustained — vacuous.
4. **No declared allowed group** leaves port-level vs bundled structure undefined, so the bundling
   objection is unfalsifiable rather than investigated.
5. **Conflating static conversion cost with causal realization cost** assigns a price from a
   picture of wires; the context forbids this: a price inequality obstructs conversions and is not
   automatically a protocol or physical energy.
6. **Ranking rules by one "complexity" number**: in small cases it is algebraically determined by
   a baseline (flattening rank, time-cut rank, observability rank); stop benchmarking it as an
   independent predictor.

## 5. Findings

- **F1.** Static structure should be rank/support/orbit based; entropy is representative-dependent
  under the declared static free operations.
- **F2.** "Sustained" needs a non-triviality predicate (non-constant local basis changes), else
  every wiring tensor qualifies.
- **F3.** The two orbit groups (port-level vs party-bundled, `GL(4)^3`) must be classified
  separately; most disputed multipartite distinctions live in the difference between them.
- **F4.** Minimality should order by ports before nonzeros, so numerical coincidences do not
  dominate the "small-world" label.
- **F5.** Arithmetic dimension count in the bundled calibration: tensor space `C^64`, orbit group
  `GL(4)^3` of complex dimension `3·4^2 = 48`, while 3-cell Boolean graph tensors have support at
  most `2^3 = 8` among 64 basis entries. Graph tensors are far from generic, so a complete
  invariant problem is small but not automatic from dimension counting.

## 6. Surprises

- **S1.** Modular rank lower bounds rational rank, so a "same cut rank" claim tested modularly can
  pass where exact rational ranks differ — a mechanical source of false Class III/IV labels. Every
  such claim needs the label that generated it.
- **S2.** Zero-cost output translation can move an instance across strata; the classification is
  discipline-relative, and computing it before and after freeing translations is mandatory (matches
  the context's first open target).
- **S3.** GF(2) rank of the 0/1 support matrix and rational rank of the same matrix need not agree,
  so the Boolean and amplitude stories can disagree on the same rule even after fixing support.

## 7. Open questions

- **Q1.** Is the cut-rank profile complete for 0/1 3-party graph tensors at `d = 4` under
  `GL(4)^3` (modulo the port-level subgroup), or is a finer witness needed to separate Classes
  III/IV?
- **Q2.** Where do rules 90, 102, 170 land after output translation is free and after it is
  charged? (conjectural; needs exact computation outside this lane.)
- **Q3.** Is there a bundling-invariant invariant, or is "bundling artifact" definable only
  relative to fixed physical port semantics?
- **Q4.** Is sustained organization definable on one finite region with a time cut, and equivalent
  to the sequence/composition formulation above?
- **Q5.** Two labels plus an explicit bridge, or one label with a cost parameter? The
  allowed-operation separation suggests two labels plus a bridge theorem.
- **Q6.** Which concrete task (simulator partition, state retention, sensor placement) makes
  Class III/IV small worlds decision-relevant, and does it beat the cheap baselines (flattening
  rank / time-cut rank / causal-state quotient bit cost)?
