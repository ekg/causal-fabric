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
interpretation and are verified on declared projective matrices in
`round26_lab` rather than separately formalized in Lean.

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
