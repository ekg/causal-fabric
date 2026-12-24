# Historical refuted ledger — `round20_baseline_repair` (baseline `2fa96cc`)

Independent from-scratch reproduction of the Round-19 baseline repair.

Historical claims at reference snapshot `64cb316` (Round-19 lanes
`round19_gap`, preserved in `claims.tsv` with status `refuted`):

* R19GAP-07 historical: pairwise table rows incl. `(4,5)=144`, `(4,6)=648`,
  `(4,7)=2916`, `(5,7)=6480`, `(5,8)=34560`, `(5,11)=5242880`, `(6,7)=9720`.
* R19GAP-08 historical: `G*` (`|X|=4`, `m=7`, all 21 identity pair outputs)
  realizable product `2916` (written with the arithmetic typo `2916 = 2·3^6`,
  which equals 1458; 2916 = 4·3^6), profile `(3,3,3,3,3,3,4)`; `R4*=1458`;
  `Δ=1` bit; claim that all 16 profiles with product ≤1458 are infeasible.
* R19GAP-09/11 historical: `Δ(tG*) = t` bits unbounded and constant product-gap
  density `1/(2+6 log2 3)`.

**Refutation (independently reproduced here).** In the standard message model
a discrete partition is self-injective (`meet(id,id)=id`), so it may repeat on
constrained edges.  The witness

`0011, 0101, 0110, 0123, 0123, 0123, 0123`

has all pairwise meets discrete and product `2^3·4^4 = 2048`.  Exhaustive scan
of all `C(21,7)=116280` multisets of 7 from the 15 partitions (constants
included) gives unique optimum 2048, profile `(2,2,2,4,4,4,4)`, 158 feasible
multisets.  Collision minimum table `a(1..4)=(6,2,1,0)` implies
`Σ a(q_i) ≤ 6` and `(Π q_i)^2 ≥ 2^22`, hence `Π q_i ≥ 2048`, attained by the
witness.  R4* remains exactly 1458 for both `q_i∈[1,4]` and `q_i∈[2,4]`; the
combined valid bound `max(R4*,R4c)=2048` equals the optimum, so the standard
model combined gap is zero.  The R4*-only exact log-product gap is
`log2(1024/729) ≈ 0.490225` bits (verified exactly in `(49/100,50/100)`), not
1 bit.

**What survives.**  The all-distinct-partitions-only variant still has exactly
one feasible 7-subset, profile `(3,3,3,3,3,3,4)`, product 2916; it is retained
only as an explicitly labelled non-message-model variant.  The 512-network
census and the 3-edge structural counterexample (`Δ=1` bit, realizable product
8 vs R1 product 4) are not affected by this refutation.

**Baseline typo/scan record.**  At baseline `2fa96cc`, the old formula
`2916 = 2·3^6` still appears in the Round-19 historical ledger/claims and in
`manuscript_necessary_organization.md`, and several coordinator-owned root
docs still present 2916/Δ=1 as current.  Exact path/line inventory is in
`data/results.json` (`repo_reflexive_clique_qmin_scan_inventory`); root files
were not edited by this lane.
