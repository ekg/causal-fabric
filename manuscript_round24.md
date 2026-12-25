# The Cost of Causality in Distributed Representation (Round 24 — focused manuscript)

Starting snapshot: clean `f92944e`, integrating the audited `cadence-lean`
local-recursion architecture.

## 1. Endogenous-time semantics

We define finite event structures with no primitive clock: events carry local
nodes, declared causal dependencies and local successor chains; causal order
is their strict partial order. Local pass counts are derived from local chains.
Downset cuts are closed under union/intersection; maximal frontiers are
antichains, while a three-event witness shows crossing boundary sources need
not be antichains, so interfaces must retain boundary traces/edges rather than
maximal events alone. Finite deterministic residual equivalence supplies the
interface quotient; event-chain refinement preserves causal reachability among
primitive events while changing raw event count/height. A layering/rank yields a
synchronous coordinate as an explicit specialization, not an assumed clock.
Cadence's `Now`/`Recursion`/`Arrow` local present (`run` takes no time argument;
`now=st.n`; pass strictly advances) is hashed and contracted in
`CausalCommitment`/`CausalCadenceBridge`: iterating a clockless commitment
contract advances passCount by exactly n; message flows have send before receive;
asynchronous compatibility is a family of message flows on one event structure.
Direct cross-toolchain import was not used (Cadence Lean v4.35.0-rc21 versus
this project v4.37.1); the audited contract interface and source hashes are
recorded explicitly.

## 2. Delayed compatibility law

For the source-indexed special class, with q-ary symbols, two source symbols
per commitment, one symbol emitted per stream per commitment, and pairwise
recovery by D subsequent commitments:

Theorem (collision converse and prime-power construction). For every q>=2,
`M_q(D) <= (q+1)q^D`; for every prime power q the bound is exact via the
projective/truncated-power-series family `Y_a=A+a(z)B` (deg a<=D) and
`Z_b=zb(z)A+B` (deg b<D). Determinants are `a'-a`, `z(b-b')`, or the unit
`1-zab`, so every pair has determinant `z^k u(z)` with `0<=k<=D`, `u(0)!=0`,
adjugate causal inverse and exact zero-deficit recovery. This family is
`P^1(F_q[z]/(z^(D+1)))` of size `q^(D+1)+q^D`. At D=0, q=6 gives a strict
scope counterexample (Tarry's theorem excludes affine plane order 6; max
streams 3 < upper 7); exact composite-q and async laws remain open.
Finite-horizon collision recurrence and Lean `CausalDelay` prove the upper
bound under exact finite averages without probability measures or supremum
attainment.

## 3. Compatibility graphs, higher order, memory, spatial and deadlines

- Weighted collision gives `sum w <= (q+1)q^D alpha_w`, hence
  `chi_f(H) <= (q+1)q^D` necessary; exact D=0 is graph homomorphism into the
  partition-orthogonality graph `Orth_q`, with `Orth_2=K3`, hence exactly
  3-colourability. Exhaustive checks cover 1,099 graphs <=5 vertices.
  `KG(6,2)` has exact `chi_f=3` (six-star primal cover + uniform dual weights)
  but `chi=4`, so the fractional bound is not sufficient. Lean `CausalGraph`
  proves the weighted/fractional obstruction.
- For k-out-of-m recovery the collision converse is
  `M_{q,k}(D) <= (k-1)q^(D+1)(1-q^-k)/(1-q^(1-k))`. At D=0 this reduces to
  q-ary MDS codes: binary `M_{2,3}(0)=4`; candidate floor 6 at
  `q=2,k=4,D=0` is non-sharp since `A_2(6,3)=8<16` gives `M=5`. GF(4) [5,3]
  gives `5 <= M_{2,3}(1) <= 9`. Smith invariant-factor valuations control
  inverse pole/delay more sharply than determinant valuation (`M2` det val 3
  but factor vals (1,2) and delay 2; `zI3` det val 3 but delay 1). Chain-ring
  counts verify `|P^1|=6,12,24`.
- Memory: per-stream encoder `<=q^D` states, common encoder `<=q^(2D)`, general
  decoder `<=q^(4D+2)` with exact finite-window simulations; residual/Hankel
  lower bounds give `>=q^D` states for the declared streams. Memoryless q=2
  encoders collapse to max 3 streams at D=1 (not 6); q=2,D=0 partition
  assignment has 6 K3 assignments all equivalent. Lean `CausalMemory` proves
  the residual-state lower-bound principle.
- Spatial: four-site layout conflict gap 2 recovered; path burst needs
  `L+k-1` ticks and exhibits separate causal-cone/capacity satisfaction with
  no joint attainment at `L=2,k=2,T=2`; dedicated relays obey `D_total=D+L`;
  interaction-line metric axioms and Rule-150 ring invertibility iff `3∤n`
  and causal cone are verified. Lean `CausalSpatial` proves the line metric and
  path causal order.
- Deadlines: block-window cost profiles define `C_causal(F,D)`, `C_infty`,
  `Delta_D`, `T_epsilon` and state-limited variant. C5 has exact
  `C_t=ceil(5t/2)`, `C_infty=5/2`, `Delta_0=1/2`, collapse at D=1; burst
  headers `C_t=rt+e` give `C_causal=r+e/(D+1)` and exact `T_epsilon`; F_{1,1}
  and F_{1,10} share `C_infty=1` with `T_{1/10}=9` versus `99`; fixed state cap
  preserves gap `e/(S+1)`. Lean `CausalRegularization` proves the burst/state
  gap laws.

## 4. Non-Shannon frontier and binary 13/5 code

The AIRR working paper ARR-2026-2S971N6HCZ8ZRSK1 v1 (Eriksson, 2026, DOI
10.5281/zenodo.25233892; canonical PDF sha256 `fd981bc8...`) is a screened
working paper, not peer reviewed. Independently reconstructing its Table 6
dual certificate in exact rational arithmetic yields exactly
`4172 H(X) - 10626 u`, hence `298 H(X) >= 759 u` conditional on the paper's
copy-lemma inequalities (`*` and C163); the derivations of those inequalities
are cited, not re-proved from entropy primitives. Round-23 Zhang-Yeung gives
`28/11`; source-certified `759/298 > 28/11`. The supplied binary assignment
(11 messages x 5 bits, 13 positions) independently verifies receiver
disjointness and explicit `5x13` decoders `D_i V_i=I_5`, `D_i V_j=0` for
interference, giving broadcast cost `13/5` (symmetric rate `5/13`); combined
with Lean `Round23Linear` Ingleton bound `13t<=5H`, linear capacity is exactly
`5/13`. Frontier: `28/11 <= 759/298 <= C_infty <= 13/5` with the middle bound
conditional; exact nonlinear capacity open.

## 5. Evidence, scope and open frontier

All central claims are exact int/Fraction/GF(2) or Lean-checked; bounded
experiments never become asymptotic claims. No priority/completed-theory,
physics, biological or agency claim is made. Open frontiers: composite-q/async
exact delay law, general graph characterization between fractional and
chromatic bounds, exact higher-order D>0 and MDS classification, memory
minimality for all optimal codes, universal causal geometry/regularization,
and from-scratch proof/Lean formalization of the 9/8-variable copy-lemma
inequalities. Historical Rounds 1–23 claims, refutations and provenance
preserved (see claims.tsv first 5,655 rows and post-audit records).
