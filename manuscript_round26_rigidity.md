# Rigidity and Necessary Memory in Causal Representation

## Abstract

We correct a vacuity defect in the Round-25 time-varying formalization, prove
that every finite deterministic causal encoder at maximal compatibility and
minimal memory has a bijective length-D history-to-state map from every state
and transition incidence matrix satisfying `A^D = J`, and show that this does
not force conjugacy to a shift register under a fixed input-preserving state
relabeling.  The cumulative-input recoding `u_n = x_n + u_{n-1}` is an exact
operational counterexample preserving memory, compatibility, delay and path
incidence while changing synchronization and requiring state-dependent input
relabeling for equivalence.  Exact prefix collision, transition-graph,
resource-bound and inverse-reconstruction results are stated with explicit
scope; all conjectural or open generalizations are marked.

## 1. Baseline and vacuity correction

Round 25 is preserved at commit `d025a7b`.  The historical
`PhasedCausalEncoder` combines a finite state space with an unbounded strictly
increasing phase map and is consequently uninhabited for nonempty alphabets;
its phase-slice memory theorem and dependent network tradeoff theorem are
vacuous and are recorded as a retraction.  The replacement
`ReachableSliceEncoder` keeps the state type unrestricted while requiring
finite phase slices; it has explicit inhabited and saturated instances and a
genuine phase-D slice memory lower bound (`Round26/CausalTimeVaryingRemediation.lean`).

## 2. Rigidity at the extremal boundary

Let `enc` be a finite deterministic `CausalEncoder q m` with correct pair
decoders at delay `D`, `m=(q+1)q^D`, and `|State|=q^(2D)`.  From the Round-25
saturation theorem and history-injection lemma, for every state `s` the map
`h ↦ applyList enc s h` from length-D source words to states is injective; since
domain and codomain have equal cardinality, it is bijective.  Consequently
degree-D path counts are exactly one.  Defining transition adjacency
`A_{st} = |{x : enc.step s x = t}|`, induction on D shows
`(A^D)_{st}` equals the number of length-D words from `s` to `t`; hence
`A^D = J` (all-ones matrix).  Row sums are `q^2` and are formalized in `Round26/CausalRigidity.lean`
together with the all-state bijection, exact path counts and `A^D=J`; for
`D≥1` zero-one entries, column sums, `P^D=(1/N)J`, and the
`N-1`-dimensional nilpotent nonprincipal subspace follow by the exact path
interpretation and are recorded analytically; the lab records exact rational `P^D=(1/N)J`, ranks and matrix powers, while nilpotency on the sum-zero subspace is an analytic consequence not separately theorem-mapped in Lean.

## 3. Failure of naive shift-register rigidity

Take `V=F_q^2`, define transformed source `u_n=x_n+u_{n-1}` with `u_{-1}=0`,
and store the last D transformed pairs (binary q=2, D=1,2 verified
operationally).  State count is `q^(2D)`, every pair decoder recovers `u_n` and
then `x_n=u_n-u_{n-1}` with delay ≤D, and the transition incidence matrix still
satisfies `A^D=J`.  However repeated zero inputs leave the cumulative state
unchanged forever, whereas the ordinary shift register forgets its initial
state after D symbols.  For D=1 no fixed state permutation preserving original
inputs conjugates them (`Round26/CausalRecoding.lean`).  A state-dependent
bijective input-edge relabeling `x' = u_n` supplies the natural equivalence;
resources required to implement any recoding must be charged separately.

## 4. Exact prefix, transition and resource results

For the projective family on verified small grids, exhaustive
nonzero-difference enumeration confirms the prefix law
`K_r(u,v)=q^(D+1-r)` for source prefixes sharing a prior state and differing in
the first symbol.  Exhaustive binary matrix enumeration for `A^2=J_N` at N=2,3,4
finds no solutions below N=4 and 12 labeled solutions at N=4 in one isomorphism
orbit (the binary de Bruijn graph), consistent with known central-groupoid
literature.  The candidate universal bound `M_q(D,S)≤(q+1)√S` is false: the
projective q=2,D=1 construction gives S=2, M=5 (`25>18`), and larger grids give
further violations; full projective-subfamily frontiers are exact, while
arbitrary nonlinear optimization remains open.

## 5. Inverse reconstruction and scope

Extremal external behavior determines state count and transition incidence
counts, but not the labeled transition system up to fixed state conjugacy.  The
cumulative recoding and automata/residual equivalence give the first levels of
an inverse hierarchy.  General finite-mixing/central-groupoid classification,
nonlinear prefix laws, general nonlinear resource regions and full geometric
reconstruction remain explicit research directions; no priority or
physical-spacetime claim is made.


## 6. Formal definitions and proof details

**Definition 6.1 (finite causal encoder).**  For `q>=2` and stream count `m`,
`CausalEncoder q m` consists of a finite decidable state type `State`, initial
state `init`, deterministic transition `step : State -> Source q -> State`, and
outputs `out : Fin m -> State -> Source q -> Fin q` with
`Source q = Fin q × Fin q`.  The length-n output word `outWord enc s i u` is
defined recursively by `out i s (u 0)` followed by the tail from `step s (u 0)`.

**Definition 6.2 (delay-D pair decoding and saturation).**  `Decodes enc D`
requires for every distinct `i,j` and every state `s` that the pair of length-
`(D+1)` output words determines the first source symbol.  `SaturatedD enc D`
requires output-symbol surjectivity at every state and existence of exactly one
colliding stream for any two continuations with different first source symbols.

**Theorem 6.3 (all-state history bijection).**  Assume `q>=2`, `Decodes enc D`,
`m=(q+1)q^D`, and `|State|=q^(2D)`.  Then for every state `s` the map
`h : Fin D -> Source q  |->  applyList enc s (List.ofFn h)` is bijective.
*Proof.*  Round-25 saturation gives `SaturatedD enc D`; the history-injection
induction `hist_injection_aux` proves injectivity from every `s`; domain and
codomain both have cardinal `q^(2D)`, so finite bijectivity follows.  This is
`CausalRigidity.allState_hist_bijection`.

**Theorem 6.4 (transition-path identity).**  Define
`A[s,t] = #{x : Source q // step s x = t}` and
`pathCard enc n s t = #{u : Fin n -> Source q // applyList enc s (List.ofFn u)=t}`.
Induction on `n` gives `(A^n)[s,t]=pathCard enc n s t`; Theorem 6.3 gives
`pathCard enc D s t = 1`, hence `A^D = J` (the all-ones matrix), formalized by
`transitionMatrix_pow_eq_one`, with row sums `q^2` (`transitionMatrix_row_sum`).
*Consequences.*  Third-moment matrix algebra gives constant row and column
sums `q^2`; for `D>=1`, a repeated nonzero entry in `A` would create two
length-D walks between some pair, so `A` is 0-1; `P=A/q^2` satisfies
`P^D=(1/N)J_N`, and its restriction to the sum-zero subspace is nilpotent.
These consequences are verified on projective matrices in the exact lab; the
Lean module formalizes the bijection, exact path counts, `A^D=J` and row sums.

**Proposition 6.5 (no naive shift-register conjugacy).**  Let `q=2,D=1` and
let `V=Fin 2 × Fin 2` with coordinatewise XOR.  The cumulative transition
`C(s,x)=s XOR x` and ordinary shift transition `S(s,x)=x` cannot satisfy
`phi(C(s,x))=S(phi(s),x)` for any bijection `phi : V -> V`: setting `x=0`
gives `phi(s)=0` for all `s`, contradicting injectivity.  Formalized as
`CausalRecoding.cumulative_not_fixed_input_conjugate`.

**Proposition 6.6 (operational cumulative decoder check).**  For `q=2,D=1,2`
the cumulative state (`u_n` for D=1; last two `u` pairs for D=2) has `q^(2D)`
states and transition matrix `A^D=J`.  Exhaustive enumeration of all pair
decoders, states and source words confirms recovery of the original first pair
`x_0=u_0-u_{-1}` with delay D; the transformation is an invertible causal
recoding (`u_n=x_n+u_{n-1}`, inverse `x_n=u_n-u_{n-1}`), is a state-independent
translation for every input word, and is not synchronizing.

**Theorem 6.7 (exact-hypothesis prefix law).**  Let `agree : S -> Prop` and
`full : S × C -> Prop` on finite sets, with `full s c => agree s`, exact-one
`forall c, exists! s, full s c`, conditional per-stream match count m on
agreeing streams, and `|C|=m*k`, `m>0`.  Double counting
`sum_s #{c : full s c} = |C|` gives `|agree|*m=m*k`, hence `|agree|=k`.
With `m=q^k` and `|C|=q^(2k)`, `k=D+1-r`, this is `q^(D+1-r)`
(`CausalPrefixDesigns.prefix_collision_law`).  The conditional uniformity
premise is explicitly assumed; projective grids verify it exhaustively.

## 7. Exact tables and computational certificates

**Projective prefix/design certificate.**

| q | D=0 OA | max orthogonal family | nested prefix sizes |
|---|---:|---:|---|
| 2 | OA(4,3,2,2) | 3 | 2,1 for D=1; 4,2,1 for D=2 |
| 3 | OA(9,4,3,2) | 4 | 3,1 for D=1 |

The exhaustive q=3 balanced-partition enumeration finds 280 partitions, 4
affine partitions, 840 maximum orthogonal families of size 4; exactly one (the projective/affine family) contains only affine partitions and 839 contain a non-affine partition; hence nonlinear memoryless extremizers exist
for q=3, while all six balanced q=2 Boolean functions are affine.

**Transition graph classification and prior art.**

| N | binary A^2=J solutions | isomorphism orbits | central-groupoid identity |
|---:|---:|---:|---|
| 2 | 0 | 0 | vacuous |
| 3 | 0 | 0 | vacuous |
| 4 | 12 | 1 | all 12 verified |
| 9 (B(3,2)) | standard | prior-art studied | verified |

For `Q=2,3,4`, `B(Q,2)` is exactly the line digraph of `B(Q,1)` (adaptive edge
state splitting) and satisfies the central-groupoid law
`(x*y)*(y*z)=y`.  The Curtis-Drew-Li-Pragel paper and Boykett orderly-algorithm
preprint are the primary prior-art references; no novelty claim is made for the
classical `A^2=J` classification.

**Resource counterexample table.**

| q | D | exact frontier (S,M) | exact violation |
|---:|---:|---|---|
| 2 | 1 | (1,3),(2,5),(4,6) | 5^2=25 > 3^2*2=18 |
| 2 | 2 | (1,3),(2,5),(4,9),(8,10),(16,12) | 9^2=81 > 9*4=36 |

The jump from (2,5) to (4,6) records a doubling of memory to add one stream in
the projective family, so the proposed universal inequality fails and naive
stability is not monotone.  A universal nonlinear stability theorem is not
claimed.

**Recoding hierarchy table.**

| level | shift vs cumulative D=1 binary |
|---|---|
| fixed-state input-preserving conjugacy | no (24 permutations checked) |
| global input/output relabeling | no |
| state-dependent input-edge relabeling | yes (`x' = s XOR x` bijective) |
| causal invertible recoding | yes (`u_n=x_n+u_{n-1}`, inverse `x_n=u_n-u_{n-1}`) |
| bounded-memory conversion | yes (same 4 states, 6 streams, delay1, 0 extra states) |
| resource-profile equivalence | yes (same incidence J4, q, D, delay) |
| contextual equivalence | no (zero inputs merge shift states, preserve cumulative states) |

## 8. Scope, limitations and verification

The rigidity results are all-D for finite deterministic encoders at exact
saturation/state equality; the prefix design/OA analysis and nonlinear search
are exact on declared grids; transition graph enumeration is exhaustive only
for N<=4; stability/resource results are exact for the declared projective
subfamily; contextual/recoding classification is scoped to the D=1 binary
counterexample.  General nonlinear extremizer classification, arbitrary-D
equivalence classification and larger-N nonisomorphic central digraph
classification remain explicit research directions.  All commands, manifests,
Lean axioms and independent audit reports are recorded in the repository; no
priority or physical-spacetime claim is made.
