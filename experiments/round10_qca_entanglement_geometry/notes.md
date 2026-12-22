# Round-10 lane W9 `qca-entanglement-geometry` — exact entanglement geometry for finite QCA circuits and boundary transducers

Owner: `round10-qca-entanglement-geometry` (`experiments/round10_qca_entanglement_geometry/`,
`tests/test_round10_qca_entanglement_geometry.py`).

Status labels: **proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**.  Every finite scan below is bounded and exact; a
finite scan never establishes an asymptotic or continuum claim.

Arithmetic declaration: dense amplitudes and Schmidt ranks are exact rational
`Q` (`fractions.Fraction`; ranks by gcd-normalised integer elimination on
integer-scaled matrices after clearing denominators; flat spectra certified by
the exact integer Gram identity).  Linear/subspace and stabilizer computations
are exact `GF(2)`.  Entropies in bits are exact integers for flat spectra
(`S = log2 rank`) and exact rational/log2 arguments otherwise.  Floating-point
quantities only appear as rounded supporting bounds derived from exact purity
and are explicitly named `_num` in `data/results.json`.

---

## 1. Definitions and declared model

### 1.1 Pure-state Schmidt data and entanglement entropy

For a bipartite pure state `|psi> = sum_{a,b} M_{ab} |a>_A |b>_B` with
`M in Q^{d_A x d_B}` (unnormalised allowed; rank and purity are scale
invariant):

* **bipartite Schmidt rank** `r = rank_Q(M)`;
* **squared Schmidt coefficients** `p_k = s_k^2 / ||M||_F^2`, where `s_k` are
  the nonzero singular values of `M` (equivalently the nonzero eigenvalues of
  `M M^T / ||M||_F^2`); `sum_k p_k = 1`;
* **entanglement entropy** `S(M) = -sum_k p_k log2 p_k`.
  Since `S <= log2 r <= log2 min(d_A,d_B)`, the *max-entropy bound* is exact
  whenever the rank is known.
* If `rank * G^2 = (sum A_{ij}^2) G` for the integer-scaled Gram `G = A A^T`,
  then every nonzero eigenvalue of `G/(sum A^2)` equals `1/r`, so the spectrum
  is **flat**, `S = log2 r` exactly, and the purity is `1/r`.
* The exact purity `Tr(rho_A^2) = sum G_{ij}^2 / (sum A^2)^2` gives the exact
  inequality `S >= -log2(purity)`; we use it only as a lower bound and never as
  a replacement for exact rank.

`core.schmidt_data` / `core.state_entropy_data` compute all of these.  No
floating point is needed to certify any area-law inequality reported here.

### 1.2 Tensor-network cut lemma (proved)

**Lemma 1 (cut-dimension bound).** Let `|psi>` be a pure state represented by
a tensor network whose removal of a set `C` of bonds disconnects the network
into pieces containing all `A` legs and all `B` legs, with bond dimensions
`chi_c`.  Then `rank(M_{A|B}) <= prod_{c in C} chi_c` and
`S(A) <= log2 rank <= sum_{c in C} log2 chi_c`.  Equality holds iff (i) the
map from cut indices to Schmidt vectors has full rank `prod chi_c` and (ii) all
squared Schmidt coefficients equal `1/prod chi_c`.

*Proof.* Decompose each cut bond in a basis and expand the contraction: `|psi>`
is a sum of at most `prod chi_c` product terms `|a_i>_A |b_i>_B`; hence the
Schmidt rank is at most the number of terms, and the entropy of any `r`-outcome
probability distribution is at most `log2 r`, with equality iff uniform.
Equivalently for a single wire of local dimension `d` (bond dimension `chi=d`)
across the cut, `S <= log2 d`; for `m` wires, `S <= m log2 d`.  This is the
"area law" bound.  Qed.

**Hypotheses that matter.** (H1) every energy/dynamical coupling crossing the
cut is accounted for by a cut bond of the declared dimension; (H2) the network
has a genuine cut set disconnecting `A` from `B` (no unaccounted hyperedges);
(H3) for a circuit, bond dimension per crossing gate must be its **operator
Schmidt rank** across the local cut, not a naive node/gate count (see §6).

Equality witnesses (exact rational/GF(2) checks in `data/results.json`):
* `m` independent Bell pairs across the cut, `m=1..4`, `chi=2`: rank `2^m`,
  flat spectrum, `S=m` bits, tight for `m log2 2`;
* one maximally entangled pair of local dimension `chi=3`: rank `3`, flat,
  purity `1/3`, `S=log2 3`;
* GHZ stabilizer states (`n=3,4`) across single-wire and multi-wire cuts:
  `S=1` bit and tight (`rank=2`);
* product state across two cut wires: rank `1`, `S=0`, strict slack against 2.

Exact MPS checks: five deterministic rational MPS instances (`n=4,5`, declared
bond dimensions `2` or `3`) at all cuts (17 cut checks): flattening rank `<=`
bond dimension at every cut (`0` failures); rank saturates the single cut bond
where the tensor is generic.

### 1.3 Declared circuits and gates

* **Lattice/geometry:** open chain `n=4..8`, even ring `n=4,6,8` (an odd ring
  has no disjoint-neighbour brickwork perfect matching without idle sites and
  is excluded from the ring scan by declaration), and 2D patches `2x2`, `2x3`,
  `2x4` (`n=4,6,8`) with explicitly declared four-layer edge matchings.
* **Clifford brickwork circuit:** each layer applies `H` to every site, then
  `CZ` on every edge of the matching `edges_layers[t mod L]`; gates within a
  layer are disjoint (enforced, overlapping edges raise an error).
* **Dense rational circuit:** each layer applies the dense two-qubit rational
  orthogonal gate `DENSE2` on each matching edge, then `R1` (even layers) or
  `R2` (odd layers) on every site, where
  `R1=[[3/5,4/5],[-4/5,3/5]]`,
  `R2=[[5/13,12/13],[-12/13,5/13]]`,
  and `DENSE2` is a product of six rational Givens rotations; it is verified
  orthogonal, all 16 entries nonzero, and operator Schmidt rank `4` across
  `1|1`.  All amplitudes remain in `Q`.
* **Stabilizer convention:** `m`-qubit Pauli packed as `X` bits `0..m-1`, `Z`
  bits `m..2m-1`, phases ignored; pure state entropy across party `A` is
  `S(A)=|A|-dim L_A`, where `L_A` is the subgroup of the Lagrangian stabilizer
  `L` supported only on `A`.
* **Operator entanglement:** for a bipartite operator `U` across `A|B`, the
  reshuffled matrix `R(U)` has rows `(a_in,a_out)`, columns `(b_in,b_out)`;
  its rank is the operator Schmidt rank and `S_op(U)` is the Shannon entropy of
  `s_k^2/||U||_F^2`.  The Choi state `|U>>` on `2n` qubits (`input` then
  `output`) has entanglement across `(I_A,O_A)|(I_B,O_B)` equal to `S_op(U)`.
  For Clifford `U`, `|U>>` is a stabilizer state and the formula above gives
  `S_op` exactly as an integer with flat spectrum.

### 1.4 Classical CA / boundary convention

Rule convention: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; linear part
`(a,b,c)` means `y_i = a*x_{i-1} + b*x_i + c*x_{i+1}` over `GF(2)` with
`x_{t,-1}=u_L`, `x_{t,w}=u_R`.  `a` is the left-neighbour coefficient and `c`
the right-neighbour coefficient (Rules 90: `(1,0,1)`, 102: `(0,1,1)`, 170:
`(0,0,1)`, 150: `(1,1,1)`, 60: `(1,1,0)`, 204: `(0,1,0)`).  The Round-9
observability rank is `r(w,T) = rank_GF(2)` of the stacked row functionals
`e_0^T A^t`, `e_{w-1}^T A^t` for `t=0..T`, and the Round-9 theorem (ADD-C1)
gives
```
r(w,T) = min(w, (a+c) T + 2)          (a+c in {0,1,2}, w,T declared)
```
with `w=1` handled by the same `min(1, ...)` and `a=c=0` giving
`min(w,2)` for `w>=2` and `1` for `w=1`.

---

## 2. Theorem 2 (proved): boundary-transducer entropy bridge

**Theorem 2.** Let `O: GF(2)^w -> GF(2)^{2(T+1)}` be the boundary-observation
map of the declared additive CA block (initial internal state `x in GF(2)^w`,
zero external ports, `y_t=(x_{t,0},x_{t,w-1})` for `t=0..T`).  Let
`|Psi_O> = 2^{-w/2} sum_x |x>_A |O x>_B`, where `A` carries the `w` initial
block qubits and `B` carries the `2(T+1)` boundary-time qubits.  Then
1. `|Psi_O>` is the uniform linear-support code state of the graph code
   `C_O = {(x, Ox)}` of dimension `w` (a stabilizer state iff `C_O` is
   self-orthogonal; the entropy formula below does not require that);
2. `rank(M_{A|B}) = 2^{lambda}`, the spectrum is flat, and
   ```
   S(A) = lambda_M(A) = r_M(A) + r_M(B) - dim C_O
        = w + rank(O) - w = rank(O) = r(w,T)
        = min(w, (a+c)T + 2).
   ```
3. The structural two-sided light-cone width
   `W_struct(w,T) = min(w, 2(T+1))` satisfies
   `S(A) = r(w,T) <= W_struct(w,T)`, with equality for two-sided rules
   (`a=c=1`: `r=min(w,2T+2)=W_struct`) and strict inequality for some one-sided
   or centre-only rules (below).

*Proof.* For a binary linear code `C` of dimension `k` and coordinate cut
`A|B`, the flattening matrix has `2^{r(A)+r(B)-k}` distinct rows, each the
indicator of a disjoint coset of the kernel `C cap (0 x B)`, hence has rational
rank `2^{lambda}` and flat spectrum with each squared Schmidt coefficient
`2^{-lambda}` (Rounds-1/2 Lane-2 lemma).  For `C_O={(x,Ox)}`, `dim C_O=w`,
`proj_A` is injective (`r(A)=w`) and `r(B)=rank(O)`, so `lambda=rank(O)`.
The rank formula is the Round-9 additive-CA theorem (ADD-C1).  The structural
cone inequality is immediate because `rank(O) <= W_struct` since each boundary
port sees at most `T+1` initial sites and `r(w,T)` is min with those counts.
Qed.

**Corollary 2.1 (quotient bits = entanglement bits).** The Round-9 boundary
transducer's `r(w,T)` persistent state bits are exactly the bipartite
entanglement entropy (in bits) of the uniform initial-to-boundary time cut
state `|Psi_O>`.  This is a structural identity for the declared uniform
linear-support state, not a claim about arbitrary physical states or a new
cost metric; the operational quotient baseline in `context.md` remains the
count of equivalence classes.  Clocks, encoder and table costs are separate in
Round-9 and are not charged here.

Exact evidence (`data/results.json`, all `0` failures):
* rank formula scan: all 16 affine rules × `w=1..10` × `T=0..8` = **1440**
  exact GF(2) checks (`r_obs == formula_rank`);
* boundary graph entropy scan: all 16 affine rules × `w in {1,2,3,4,6,8}` ×
  `T in {0,1,2,3}` = **384** checks: `entropy_bits == map_rank == formula_rank`
  and flat spectrum;
* direct rational support flattening + flat-spectrum certificate for all 16
  affine rules × `w in {1,2,3}` × `T in {0,1}` = **96** checks:
  rational rank `= 2^lambda`, flat;
* scaled three-party graph tensors on a ring (`t=1,2`, `N=3t`,
  steps `T=t`, rules 90/102/170): party entropies
  `[2,2,2]` for `t=1` and `[4,4,4]` for `t=2`, i.e. maximal `2t` bits equal
  the local party qubit bound; exact `GF(2)` connectivity values.

**Structural vs exact observable cone.**  The exact influence set (columns of
the observation matrix with a nonzero contribution) and the exact observable
rank are compared: across all 16 affine rules × `w in {1,2,3,4,6,8}` ×
`T in {0,1,2,3}` (**384** rows, 0 failures) `rank <= #influence <=
W_struct`, and influence sites lie inside the structural cone.  In this scan
`280` rows saturate `W_struct` and `104` are strictly below it.  Representative
local-frame values at `w=8`:
* Rule 90 (`a=c=1`): `T=0,1,2,3` gives `r=2,4,6,8` equals `W_struct=2,4,6,8`
  (tight); `T=3` covers all 8 initial sites.
* Rule 170 (`a=0,c=1`): `T=1` gives `r=3` vs `W_struct=4` (strict),
  `T=2` gives `r=4` vs `6`; only the right port's `t=0` contribution and the
  left-moving chain contribute.
* Rule 102 (`a=0,b=1,c=1`): `r=3` vs `4` at `T=1`; Rule 60 (`a=1,b=1,c=0`):
  `r=3` vs `4`; Rule 204 (identity): `r=2` vs `4` at `T=1` (only the two edge
  sites at `t=0` are ever observed); Rule 150: like Rule 90 tight.
This is the structural-vs-exact distinction of Round-9 geometry: the
structural cone gives a cheap upper bound; `GF(2)` linearity can collapse it,
and for the linear graph state the exact rank is also the exact entanglement.

---

## 3. Operator entanglement vs causal cones

### 3.1 Clifford Pauli strings (proved)

Under a Clifford gate, a single Pauli string conjugates to `±` a single Pauli
string (symplectic linear action on `GF(2)^{2m}`; phases ignored).  A single
Pauli string is a tensor product of local operators across any bipartition,
so its operator Schmidt rank is `1` and its operator entanglement is `0`.
A set of commuting Pauli strings maps to a commuting set with the same
symplectic inner products; the image of the standard Lagrangian (`Z_q` on
`|0...0>`) is a Lagrangian stabilizer space whose exact stabilizer-rank
entropy is `|A|-dim L_A`.

Evidence:
* two-qubit gate table (`operator_entanglement_matrix_q`): CNOT rank 2
  (flat, `S=1` bit), CZ rank 2 (flat, `S=1`), SWAP rank 4 (flat, `S=2`),
  `DENSE2` rank 4 non-flat (purity `2915932952323458161/9100814500969140625`,
  supporting bracket `1.642038 <= S <= 2.000000`);
* all `67` Pauli strings on `n=4` with support `<=2` have operator rank `1`
  and flat spectrum; `120` evolved Pauli strings from three representative
  Clifford circuits (open `n=4,6`, even ring `n=6`) remain single Pauli
  strings of operator rank `1`;
* Clifford conjugation is `GF(2)`-linear (`160` pair checks) and preserves
  symplectic inner products (`160` checks); stabilizer generator images remain
  Lagrangian (isotropy checked on all generator pairs);
* independent exact rational cross-check: for H-free Clifford circuits
  (CNOT/CZ/SWAP) on `n=3,4`, dense rational state rank/flatness equals
  stabilizer entropy (`rank 2`, `S=1` bit in both), and rational Choi operator
  rank equals stabilizer operator rank (`n=3,4`, both rank `2`, flat).

### 3.2 Causal-cone fence bound for circuits (proved)

**Lemma 3 (circuit fence bound).** Let a circuit be a chronological sequence
of gates on declared qubits.  Fix a spatial cut `A|B`.  Decompose every gate
whose support meets both `A` and `B` into operator Schmidt form across its
local cut; gates supported entirely in `A` or entirely in `B` are local
operators.  Then for both the final state (prepared from any product or
factorised initial state across `A|B`) and the circuit unitary as an operator:
```
S(A) <= log2 rank_AB <= sum_{g crossing the cut} log2 r_g ,
```
where `r_g` is the exact operator Schmidt rank of gate `g` across the local
cut.  For a nearest-neighbour brickwork with `2`-qubit gates of rank at most
`d^2`, the bound is `2 * (# crossing gate occurrences) * log2 d` bits; the
number of crossing occurrences is the causal-cone boundary count (one per
layer that crosses the cut in a brickwork).

*Proof.* Cut the circuit tensor network along a spacetime fence between `A`
and `B` running from input to output.  It meets only gates with support on
both sides; replacing each crossing gate by its operator Schmidt decomposition
cuts the network with bond dimension `r_g` per crossing, and Lemma 1 applies.
Qed.

This bound is exact but not always tight: for a two-qubit gate on one qubit
each side, `r_g` can be `4` (`d^2`) though a single such gate acting on a
product state can create at most `1` ebit; the state rank bound can be loose
by a factor of two in log.  Both tight and slack cases occur in our exact
data (below); we never infer an entropy value from the bound alone.

### 3.3 Exact finite operator/state entanglement growth

For the declared Clifford brickwork (H-all + CZ matching), across all 33
geometry/depth rows (open `n=4..8`, ring `4,6,8`, patches `4,6,8`; depth
`1..3`, balanced/declared cut), both the state entropy and the operator
entropy are **exact integers**, with flat spectra, and both equal the fence
bound (`33/33` rows state_tight and operator_tight; exact GF(2) stabilizer and
Choi stabilizer formulas).  Examples:
* open `n=4` depth `1,2,3`: `(S_state,S_op,bound) = (0,0,0), (1,1,1), (1,1,1)`;
* open `n=6` depth `1,2,3`: `(1,1,1), (1,1,1), (2,2,2)`;
* open `n=8` depth `1,2,3`: `(0,0,0), (1,1,1), (1,1,1)`;
* even ring `n=6` depth `1,2,3`: `(1,1,1), (2,2,2), (3,3,3)`;
* patches: `2x2` `(2,2,2)` at all three depths; `2x3`
  `(2,2,2)` at all depths; `2x4` `(0,0,0), (0,0,0), (2,2,2)` (chosen column
  cut has no crossing in the first two depths).

Exact rational dense (non-Clifford) experiments:
* state rows `22` (all geometry configs, depth `1,2`): `7/22` flat (exact
  integer entropy), `11/22` saturate the exact cut rank bound; example open
  `n=4` depth `1,2`: ranks `1,4` with bounds `1,4`; open `n=6` depth `1,2`:
  rank `2` with bound `4` (slack); open `n=8` cut `4|4` at depth `2`:
  rank `4 = 4` tight.  Representative open `n=4` depth `2` dense state has
  exact rank `4`, non-flat spectrum, and exact rational purity recorded in
  `data/results.json` (`purity` fraction string); the entropy values from
  purity are supporting numerics only.
* operator rows `9` (exact rational Choi/reshuffle for small `n=4,6` and
  ring/patch): `9/9` saturate the exact gate-op-rank cut bound; e.g. open
  `n=4` depth `2,3`: rank `4 = bound 4`; ring `n=4` depth `2`: rank `16 =
  bound 16`; patch `2x2` depth `2`: rank `16 = bound 16`.  Non-flat dense
  operator spectra have exact rank and purity; the entropy bounds are labelled
  numerically supported only.
Thus non-Clifford dense circuits show rank growth bounded by the declared
causal-cone fence width; the exact rank data is the certificate, and the
entropy bracket/purity floats are supporting observations.

### 3.4 Light-cone / Heisenberg support scan

For all 33 geometry/depth circuit configurations and every site `q` and local
Pauli `X,Z,Y` (**594** single-site tests), the evolved Pauli support is
contained in the structural dependency support computed from the same layer
matchings (`0` containment failures).  `230` tests saturate the structural
support and `364` are strictly inside it.  Maximum exact and structural support
sizes in this scan are both `6` sites.  This is the finite-circuit analogue of
the Round-9 structural-vs-exact cone distinction and shows that structural
dependency sets are valid upper bounds, not equal to exact operator support in
general.

MPO bond dimensions: for a fixed open-chain ordering, the exact minimal
contiguous MPS/MPO bond dimension at cut `k` is the flattening rank (state) or
operator Schmidt rank (operator); we report exact values for selected circuits
(open `n=4` depth2, open `n=6` depth3, ring `n=6` depth2, patch `2x3` depth2),
and verify they satisfy the wire/fence bounds.  We do not introduce a new
invariant beating this flattening-rank baseline: it is the exact optimum for
that ordering.

---

## 4. Counterexamples and obstructions (exact)

1. **Nonlocal gates violate the nearest-neighbour area law.**  On an open
   4-qubit chain with cut `A={0,1}|B={2,3}`, exactly `1` nearest-neighbour edge
   crosses the cut, so the naive NN bound is `1` bit.  Applying
   `H_0 H_1 CNOT(0->2) CNOT(1->3)` produces an exact Clifford stabilizer state
   with `S(A)=2` bits (`rank 4`, flat, exact GF(2) stabilizer calculation),
   exceeding the naive NN bound.  The exact rational dense version
   `R1_0 R1_1 CNOT(0->2) CNOT(1->3)` has Schmidt rank `4`, purity
   `113569/390625 < 1/2`, so `S >= -log2(purity) > 1` bit is certified exactly
   by the rational purity inequality (supporting numeric lower bound
   `1.782215`).  The hypothesis "only nearest-neighbour cut bonds carry
   entanglement" fails.
2. **Single multiqubit gate violates naive gate-count / node-cut capacity.**
   Declare the arity-4 gate `G = CNOT(0->2) tensor CNOT(1->3)` on
   `A={0,1}|B={2,3}` as one gate node.  Its operator Schmidt rank across the
   cut is exactly `4` (flat, `S_op=2` bits), while a naive node/gate-count
   bound charging one gate at `log2 d = 1` bit gives `1` bit.  The corrected
   bond dimension is the gate's operator Schmidt rank `4`, giving bound `2`
   bits, which is tight.  A max-flow/min-cut argument on the gate dependency
   graph with unit node capacity therefore fails unless capacity is declared as
   the exact operator Schmidt rank (or local wire count) of each hyperedge.
   This is an obstruction to naive max-flow/min-cut area-law arguments, not to
   the corrected tensor-network cut lemma.
3. **Positive controls / tightness.**  Nearest-neighbour brickwork on open
   `n=4`, depth `2`, cut `2|2`: exact state and operator entropies `1,1` equal
   the fence bound `1` bit; neutral CZ crossing gives a tight finite example.
   Additive rule 90 at `w=8,T=1,2` has `r=4,6 = structural width` (tight);
   rule 170 has `r=3,4 < structural width 4,6` (bound holds but is not tight).
   All nearest-neighbour brickwork rows and all Bell/qudit equality witnesses
   satisfy the exact area-law bounds; the only observed violations are the
   explicitly outside-hypothesis nonlocal/multiqubit constructions above.

---

## 5. Limitations, scope, open risks

* **Finite and bounded only.**  All scans are exact but bounded (`n=4..8`,
  depth `1..3`, finite rule/width/horizon grids).  No claim is made about
  asymptotic growth rates, continuum limits, or QCA dispersion here; this lane
  supplies finite exact entanglement-geometry primitives for Round-10 QCA
  lanes.
* **Qubit real/rational models.**  Dense non-Clifford exact checks use real
  rational orthogonal gates over `Q`; complex amplitudes in `Q(i)` or
  cyclotomic fields are not simulated.  Stabilizer/Clifford results include
  complex-phase Clifford gates only through phases-ignored GF(2) stabilizer
  formulas, whose entropies are phase-independent.
* **Exact entropy vs numerical entropy.**  Entropy is an exact number only
  when the Schmidt spectrum is certified flat (integer `log2 rank`).  For
  non-flat rational states the exact data are rank and purity; numeric entropy
  lower/upper values are rounded supporting evidence with declared basis
  (`_num` keys) and are not certificates.
* **Ring odd sizes.**  Odd rings do not admit a two-coloring into disjoint
  nearest-neighbour matchings without idle sites; only even rings are scanned
  and declared as such.
* **Stabilizer formulas assume pure states / Lagrangian stabilizers.**  Mixed
  states, non-Lagrangian stabilizer subgroups, and noisy channels are outside
  this lane.
* **MPO baseline.**  Contiguous MPO bond dimensions are exactly the flattening
  ranks; the reported values are a baseline, not a new invariant.
* **Relation to Round-9 quotient bits.**  Theorem 2 identifies bits of a
  declared boundary-transducer observability rank with entropy of a uniform
  linear-support graph state; it is not a claim that an arbitrary physical QCA
  state or a boundary-transducer's internal cost equals entanglement, nor that
  the quotient table/clock costs are free.
* **No physical claims.**  Nothing here assigns a physical energy, hardware
  runtime, or experimental prediction; all claims are exact finite mathematical
  statements or labelled supporting numerics.

**Next step.**  Hand the exact templates (`schmidt_data`, stabilizer/Choi
entropy, fence bound, boundary-graph bridge) to the independent replication
lanes (`qm-adv`, `qca-bench`) and to the QCA model lane for cross-lane
convention alignment; then test complex/cyclotomic dense gates and 2D/3D
causal-cone fence bounds if a downstream lane needs them.
