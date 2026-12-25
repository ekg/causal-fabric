# Round-24 priority theorem: representation-independent causal time

## Definition

A finite causal realization `P=(E,<,label)` has a finite strict partial order on
events and a label in an admitted primitive repertoire.  A declared emission map
`label -> external trace word` induces a behavior `B(P)`: the set of concatenated
emission words over all linear extensions of `P`.  `height(P)` is the maximum
cardinality of a chain.  For a declared universe `U` of admissible realizations,
`tau_U(F) = min { height(P) : P in U and B(P)=F }`, with the explicitly declared
sentinel 0 when no admissible realization exists; all theorem statements about
tau restrict to `HasRealization U F`, so the sentinel is never silently
identified with a realized height.  The weighted variant
`tau_U^w(F)` minimizes `sum_{e in E} w(label(e))` over admissible realizations.

## Proved scope and non-collapse

- Nonempty `F` has `tau_U(F)>=1`; `tau_U(F)=1` iff an admissible single-event
  realization realizes `F`.
- The primitive repertoire matters: for `F={("a","b")}`, an atomic label `"ab"`
  emitting `("a","b")` gives `tau=1`, while the repertoire `{"a","b"}` forces a
  chain of height 2; including `"ab"` collapses `tau` to 1.
- Sequential composition of distinguishable traces obeys `tau(F;G) <= tau(F)+tau(G)`;
  the exact examples give `tau({a})=1`, `tau({bc})=2`, `tau({abc})=3`.
  Independent parallel composition is an antichain of height 1.  An antichain of
  two identical `a`-events also has longest-chain height 1 for the repeated
  external trace `{aa}`, whereas two distinguishable outputs `{ad}` require
  height 2: height-only duration collapses repeated identical symbols unless
  event labels/occurrences or a weighted count are declared.
- Refinement/silent events: a fixed chain `[a,sil]` with `sil` emitting the empty
  word preserves external trace `{a}` while raw height rises 1 to 2; however a
  universe that also permits `sil` in parallel still has `tau({a})=1`.  Thus
  raw event count/height is presentation-dependent and `tau` requires an
  explicit primitive repertoire/refinement map or resource valuation; no raw
  height invariance is claimed.
- Memory and duration are distinct: the parity behavior has residual-memory 2
  states but causal height 1; a fixed two-step chain has residual-memory 1 state
  and height 2.  No equality between memory and duration is assumed.
- General weighted partial-order universes, asynchronous interface semantics,
  exact regularization behavior of arbitrary tau, and computability/undecidability
  thresholds are explicit open (conjectural) frontiers; no physical-spacetime or
  unique intrinsic time claim is made.
