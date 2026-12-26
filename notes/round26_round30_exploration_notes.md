# Round 30 Exploratory Findings (Non-Normative Worker Records)

These read-only exploration records come from independent worker investigations
on `lunaroute/deepseek-4.1-flash` with scratch files under `/tmp`; they are
hypotheses/finite evidence for follow-up work, not committed proof claims and
not dependencies of the Round-30 lane's central claims unless explicitly
marked as rechecked.

## Minimal noninjective-refinement budget advantage (exploration)

A read-only search reported a minimal availability example `k=2, A=2`
(parts `[{0},{0,1}]`, one private action for component 0 and one shared action)
with `R=3`:

```
q0=0
step    = ((1,0),(0,2),(2,2))
masks   = (1,3,1)
outputs = ((0,0),(0,0),(0,1))
```

It reported a strict noninjective refinement realization at profile `(2,2)`
with 4 reachable configurations onto 3 residual classes (class multiplicities
`[1,1,2]`, component 0 supports `{0,2},{1,2}`, component 1 supports `{0,1},{2}`),
while the minimal direct-quotient/injective realization is `(3,2)` with 3
reachable configurations. Exact Round-28 exhaustive table enumeration was
reported for the bounded profiles, and the report claimed `R=3,A=2,k=2` is
minimal in the `R<=3,A<=2` search under binary outputs. This distinguishes
strict reachable refinement from direct canonical-block quotient encoding.

## k=2 marginal-minima guard-correlation exploration (exploration)

For a shared action `a` with enabled residual set `E_a` and disabled set `Z_a`,
for local family `F_i` define `Bad_i(F_i,a) = union { X ∩ Z_a : X ∈ F_i,
X ∩ E_a ≠ ∅ }`. A tested pairwise condition `GC(F_0,F_1,a)` says for every
`X in F_0`, `Y in F_1`: if both are `a`-ready then `X ∩ Y ⊆ E_a` (equivalently
the availability observation is constant on each support intersection). The
worker reported:
- over 78,640 marginal-minimal feasible canonical specs for `k=2` (exhaustive
  `R<=3,A<=2` plus `R=4,A=1`), 63,100 jointly feasible and 15,540 infeasible at
  `(m_0,m_1)`, with 0 mismatches of the existential criterion "there exists a
  pair of minimal local families satisfying GC for every shared action";
- random `R in {4,5}, A<=3` (2,193 specs) and network-derived specs (1,494) also
  had 0 mismatches;
- GC is refuted as *sufficient for a fixed family pair* by an exact-supportness
  example: `R=4,A=1` shared chain masks `(1,1,1,0)`, component outputs
  `(0,0,0,1)` and `(1,1,0,1)`, minimal profile `(4,3)`, where one GC-compatible
  family fails `support_not_exact` while another GC-compatible family realizes;
- in the six-event minimal families, exactly 1 of 25 size-6 pairs satisfies GC
  and the solver's `(6,6)` realization uses it.

The worker labels the universal criterion **conjectural**, not proved; this is
a promising follow-up direction beyond the committed Round-30 characterization.

## Additional bounded duplicate-support explorations (negative)

- Targeted random `R=4,A=3,k=2` search: 11,084 unique specs main run + 5,468
  replication; 1,813 feasible-candidate specs compared distinct vs multiset
  Pareto frontiers; 362 specs had multiset-only feasible profiles (all
  dominated by distinct-only feasible profiles, 0 Pareto-essential hits);
  125 locally viable specs were excluded by caps/timeouts, profile coordinates
  capped at 4 (partial `nmax=5` sample).
- `A=3,R=3,k=2` structured exact search over fixed-point/max-total bounds:
  reports 66,919 unique specs with `maxn=3,max_total=6` and 0 hits (bounded).
- Additional duplicate searches over small `R<=3` domains and network spaces
  found no Pareto-essential duplicate supports; see
  `notes/round26_round30_duplicate_worker.md`.

All universal duplicate-elimination statements remain open/conjectural beyond
the proved canonical-guard/congruent-elimination theorem and declared finite
domains.


## Compact paired residual/support run-graph characterization (exploration)

An independent worker reformulated feasibility as a paired residual/support
least-reachable run graph: choose support tuples `X_{i,s}` (multiplicity
allowed), canonical readiness `ready_i(s,a) := X_{i,s} ∩ En_a ≠ ∅`, targets
`tau(i,s,a)` with `Step_i(X_{i,s},a) ⊆ X_{i,tau}`, start `(q0,(0,...,0))`,
require `mask_a(q) = AND participant ready_i(s_i,a)` at every reachable pair,
and require every local state `(i,s)` to occur in at least one reachable pair.
Scratch checks matched the committed solver on declared finite domains with 0
diffs. Redundancy toggles showed that several local prechecks are implied once
candidate support closure/initial membership/Step containment/least reachability
and local-state reachability are enforced, but dropping output consistency or
I-closure is refuted by explicit counterexamples, and replacing least closure
with an arbitrary closed set `J` is refuted (extra unreachable pair accepted).
No acyclicity condition is needed; cycles can realize duplicate-state
reachability. Inclusion-minimal target restriction remained empirically
supported but unproved. This is an exploratory equivalent formulation, not a
replacement for the committed manuscript characterization.

## Additional adversarial exploration records (non-normative)

- A two-shared-action `R=3,k=2` witness (`parts=[[0,1],[0,1]]`,
  `masks=[3,2,3]`, `step=[[1,2],[1,2],[2,2]]`,
  `outputs=[[1,0],[0,0],[0,1]]`) has unique marginal families at `(2,2)` with
  all relaxed support conditions exact and fails solely by `guard_correlation`;
  exact frontier `[(2,3),(3,2)]`.
- A `k=3,A=2,R=2` witness (`parts=[[0],[1,2]]`, `masks=[1,2]`,
  `step=[[1,0],[1,1]]`, constant outputs) rejects all 64 cutoff profiles
  `[1..4]^3` despite all pair projections being realizable (nonempty pairwise
  realizability does not extend to the full group at this size).
- Seed 565 and seed 280 examples (documented in worker record) illustrate
  misleading per-component constancy: constant outputs/private readiness can
  coexist with joint guard-correlation obstructions.
- Additional duplicate-support searches by exploration workers: 7,620 unique
  quotients exact in `k<=2,A<=2,q_raw<=4` grid; 40,000 random specs; 1,813
  feasible-candidate A3/R4 specs; 66,919 A3/R3 specs; all bounded searches
  found zero Pareto-essential duplicate supports. One worker reported 8,552
  multiset-only feasible profiles in a 6,048-quotient R=2 domain, 1,052
  "genuine" (enough distinct supports available yet distinct-only failed), all
  dominated by strictly smaller duplicate-free profiles. These numbers are
  exploratory and differ in enumeration convention from the committed
  `duplicate_search.py` 6,012-quotient all-output domain; the committed exact
  check is authoritative for the lane.

## Support-join factorization and identical-marginal nonuniqueness (exploration)

An independent exploration characterized the support-join
`P = {(q,c): q in intersection_i supp_i(c_i)}` for a realization's reachable
residual/config graph `J`. Always `J ⊆ P`; equality `J=P` holds iff every
support-compatible tuple is reachable and every reachable tuple has singleton
support intersection (`|J|=|P|`). Two distinct obstruction modes occur:
`M` (reachable tuple has >=2 residual intersection) and `U` (compatible tuple
unreachable). The worker reported:
- minimal `k=2,A=2,R=2` `(2,2)` spec (both actions shared, `masks=(3,1)`,
  `step=((1,1),(1,1))`, constant outputs) has two valid realizations with
  identical marginal projections and different reachable sets (`J3` size 3
  exhibiting both M and U; `J4` size 4 M-only); `J=P` also achievable in a
  different support layout;
- `seed8` at profile `(3,2)` has 7 distinct reachable joint sets sharing the
  same marginal projections (all singleton intersections, U-only differences),
  including one `J=P` and six strict `J≠P`;
- collective C3 profile `(2,4)` has 4 U-only realizations with identical
  marginals; chain specs and the six-event witness have `J=P` at all tested
  frontier profiles (six-event supports partition residuals; 12 reachable pairs
  vs 36 config product and 144 residual-config product);
- all observed strict `J≠P` examples occurred at non-Pareto-minimal profiles;
  all tested Pareto-frontier witnesses had `J=P`.

This reinforces that reachable joint correlation is strictly finer than
marginal support/config projections even when supports are exact.


## Post-audit resolution addendum

Duplicate-support elimination without changing other component budgets is proved in `manuscript_round26_round30_joint_cover.md` Theorem 4 via Round-29 canonical view-set replacement of the chosen component (other budgets/tables unchanged; canonical states have distinct exact supports; the replacement component count is bounded by 2^R). The earlier exploratory "open/conjectural" statements in this worker record are superseded for that quantifier.
