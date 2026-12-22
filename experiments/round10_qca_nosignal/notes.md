# Round-10 lane `qca-nosignal` — exact light cones, causal order and no-signaling

Owner: `round10-qca-nosignal` (`experiments/round10_qca_nosignal/`,
`tests/test_round10_qca_nosignal.py`).  Status labels: **proved**,
**independently reproduced**, **numerically supported**, **conjectural**,
**refuted**.  All computations in this lane are exact over the Gaussian
rationals `Q(i)` (no floating point).  Finite scans are declared bounded
supporting evidence; the theorems in Sections 2–4 are proved for the stated
hypotheses.

## 1. Declared model and conventions

- **Local Hilbert space:** `H_site = C^d` with `d = 2` (qubit) for every exact
  matrix routine in `core.py`.  The general statements below hold for any finite
  `d`; the implemented exact certificates are `d = 2`.
- **Arithmetic field:** exact Gaussian rationals `Q(i)` (`core.GQ` with
  `fractions.Fraction` real and imaginary parts); gates are exact unitary
  matrices over `Q(i)`; density matrices and Kraus operators are exact matrices
  over `Q(i)`.
- **Lattices:** finite open block `{0,...,N-1}` with path metric
  `d_open(x,y) = |x-y|` (trivial/absorbing boundary, no wrap, no reflection);
  ring `Z_N` with circular metric `d_ring(x,y) = min(|x-y|, N-|x-y|)`;
  infinite line `Z` with `d_line(x,y) = |x-y|` (structural/support routines
  only; exact matrices need a finite block or ring).
- **Basis ordering:** global integer index `= sum_i s_i 2^i`, so site 0 is the
  least significant bit.  Within a gate supported on sites
  `(s_0,...,s_{k-1})`, local index `= sum_j a_j 2^j`, so tuple position `j` is
  the local LSB.
- **Circuit:** ordered layers `(G_0,...,G_{D-1})` of gates, each gate a local
  unitary supported on a nonempty finite set of sites; within one layer gate
  supports are pairwise disjoint (hence gates in a layer commute).  Layer 0 is
  applied first, so the one-period unitary is `U = V_{D-1} ... V_0` with
  `V_ell = prod_{g in G_ell} U_g`.
- **Radius and depth:** gate radius `= max_{a,b in supp(g)} d(a,b)` (0 for a
  single-site gate, 1 for nearest-neighbour two-site gates); circuit radius
  `r = max_g gate_radius(g)` and depth `D = number of layers`.
- **Two operator-propagation conventions (both implemented):**
  - *Forward / carried-forward operator:* `phi_t(O) = U_t O U_t^dag`, where
    `U_t = V_{t-1}...V_0`.  A local perturbation supported in `A` at time 0 is
    carried to time `t` and its support is bounded by the future cone of `A`.
  - *Pullback / Heisenberg observable:* `alpha_t(O) = U_t^dag O U_t`.  An
    observable supported in `A` and measured at time `t` pulls back to an
    operator whose support is bounded by the backward cone of `A`.
  The theorem below is proved for both directions (they are related by
  replacing `U` with `U^dag`, i.e. reversing layer order).
- **Named exact gates:** `I, X, Z, Y, S = diag(1,i)`, rational orthogonal
  reflection `RHAD = (1/5)[[3,4],[4,-3]]`, Gaussian-rational beam splitter
  `BSPLIT = (1/5)[[3,4i],[4i,3]]`, and two-qubit `SWAP`, `CNOT` (first site =
  control, second = target), `CZ`.
- **Named local CPTP channels (single qubit):** identity, unitary `X,S,RHAD,
  BSPLIT`, mixtures `(4/5)I,(3/5)X` and `(4/5)I,(3/5)Z`, reset-to-`|0>`, and
  amplitude damping with `gamma = 16/25`; all verified exactly CPTP
  (`sum_k K_k^dag K_k = I`).

Exactness label: **proved** (definitions and exact arithmetic representation).

## 2. Theorem 1 — finite-propagation light-cone support bound

**Theorem 1 (light-cone bound).**  Let `Lambda` be a finite open block, a ring
`Z_N`, or the infinite line `Z`, with metric `d` as in Section 1.  Let
`O = O_A` be an operator supported in a finite region `A subset Lambda` (i.e.
`O = O_{A'} ⊗ I_{Lambda \ A'}` for some `A' ⊆ A`).  Let `U = V_{D-1}...V_0` be
a depth-`D` circuit of local unitary gates, with every gate support having
lattice diameter at most `r` (so circuit radius `<= r`) and with the gate
supports within each layer `V_ell` pairwise disjoint (hence the gates in one
layer commute).  Then (the disjoint-layer hypothesis is essential: two
overlapping radius-1 gates CNOT(0,1) then CNOT(1,2) placed in the same layer
send the support of X_0 to {0,1,2}, outside C_1({0},1)={0,1}; see `SA08`).
```
    supp(U O U^dag)          subseteq  C_r(A, D) := { y in Lambda : d(y,A) <= r D },
    supp(U^dag O U)          subseteq  C_r(A, D).
```
Moreover for every `t in {0,...,D}` the partial circuit `U_t = V_{t-1}...V_0`
satisfies `supp(U_t O U_t^dag) subseteq C_r(A,t)` and
`supp(U_t^dag O U_t) subseteq C_r(A,t)`.

**Proof.**  Use the tensor-support notation: an operator is *supported in* a
site set `S` if it acts as the identity on all sites outside `S`.  Two facts
are used.

*Lemma 1.1 (supports under conjugation).*  If `O` is supported in `S` and `V`
is supported in `T`, then `V O V^dag` and `V^dag O V` are supported in
`S ∪ T`.

*Proof of Lemma 1.1.*  Both `O` and `V` act as the identity on
`Lambda \ (S ∪ T)`, so in the tensor factorization
`H = H_{S∪T} ⊗ H_{Lambda\(S∪T)}` they are `O_{S∪T} ⊗ I` and
`V_{S∪T} ⊗ I`; conjugation yields an operator of the same product form with
first factor supported in `S ∪ T`.  Equivalently, any operator supported in
`T` commutes with any operator supported outside `T`, and `[O, I_{...}]=0`.

*Lemma 1.2 (one layer).*  Let `V = prod_{g in G} U_g` be a layer whose gate
supports `S_g` are pairwise disjoint (hence mutually commuting).  If `O` is
supported in `S`, then
```
   V O V^dag and V^dag O V  are supported in
   S ∪ T,   T := union_{g in G : S_g ∩ S != empty} S_g.
```

*Proof of Lemma 1.2.*  Every gate `U_g` with `S_g ∩ S = empty` commutes with
`O` (Lemma 1.1 applied to `V = U_g`, `T = S_g`) and with every other gate in
the layer (disjoint supports).  Hence those untouched gates cancel in
`V O V^dag` (`(prod_untouched) ... (prod_untouched)^dag = I`), leaving
conjugation by a product of gates supported in `T`.  Applying Lemma 1.1
repeatedly for those gates gives support in `S ∪ T`.  The same argument
applies to `V^dag O V`.  (Note that gates are assumed unitary, so
`V^dag V = I`.)

*Induction on layers for the forward direction.*  Base `t=0`: `supp(O) ⊆ A =
C_r(A,0)`.  Suppose `supp(phi_t(O)) ⊆ S_t := C_r(A,t)`.  Apply layer `t`
(`V_t`).  By Lemma 1.2, `supp(phi_{t+1}(O))` is contained in
`S_t ∪ T_t` with `T_t = union_{g in G_t : S_g ∩ S_t != empty} S_g`.  Take any
`y in T_t`.  Then there is a gate `g` with `y in S_g` and a site
`x in S_g ∩ S_t`.  Since the gate diameter is `<= r` (in the declared lattice
metric), `d(x,y) <= r`; since `x in S_t = C_r(A,t)`, there is `a in A` with
`d(x,a) <= r t`.  The triangle inequality gives
`d(y,a) <= d(y,x) + d(x,a) <= r + r t = r(t+1)`, so `y in C_r(A,t+1)`.
Hence `supp(phi_{t+1}(O)) ⊆ C_r(A,t+1)`.  This proves the first display; the
boundary cases are covered because the metric is the declared block/ring/line
metric and `C_r` is intersected with `Lambda` (no site outside the finite
lattice can be added by a gate whose support lies inside the lattice).
The pullback statement follows by applying the same argument to the reversed
layer order with `U^dag` (or replacing `U` by `U^dag`, which is again a
depth-`D` local unitary circuit with the same gate supports and radius).

*Finite-support QCA corollary.*  Suppose a one-step unitary `U` on `Lambda`
has a **declared neighborhood radius `r`** in the Heisenberg sense: for every
region `A`, `supp(U O_A U^dag) ⊆ C_r(A,1)` and `supp(U^dag O_A U) ⊆
C_r(A,1)`.  Then induction on `t` using morphism/monotonicity of the cone map
and the triangle inequality gives `supp(U^t O_A (U^dag)^t) ⊆ C_r(A,t)` and
`supp((U^dag)^t O_A U^t) ⊆ C_r(A,t)`.  If `U` is realized by a depth-`D`
local circuit of gate radius `r_g`, then taking `r = D r_g` in the theorem
gives the same bound at circuit time `D`, i.e. per QCA period.

*Composition.*  For two circuits `C1` (radius `r1`, depth `D1`) and `C2`
(radius `r2`, depth `D2`), concatenation has radius `max(r1,r2)` and depth
`D1+D2`.  The sharper chain bound `C_{r2}(C_{r1}(A,D1),D2) ⊆
C_{r1 D1 + r2 D2}(A)` follows from the triangle inequality (and is checked
exactly for repeated periods in `data/results.json`).

**Hypotheses made explicit:** finite-dimensional local tensor factorization;
exact unitarity of every gate; finite depth; finite gate support contained in
the declared lattice; disjoint (commuting) gate supports inside each layer;
gate diameter at most declared `r` in the declared lattice metric; boundary
declared as open block, ring, or line.  Dropping gate locality breaks the
bound (Section 5).  The theorem is **proved** for all finite `d` and all finite
`N`; the implementation checks `d=2` finite instances.

**Exact finite certificates (`data/results.json` `light_cone_support`).**  10
declared circuits (ring N=3,4,5; open N=4,5; depth 1–3; radius 1 and a radius-2
gate case), initial local Paulis `X,Z,Y` on up to 3 sites and adjacent 2-site
`XZ` region operators, forward certificates plus pullback certificates on
depth-≥2 circuits, and line-lattice structural certificates: **357 exact
checks, 0 failures**.  Tightness witnesses (exact support reaches distance
`r*D`): `open4_d2` (`X@0` → support `{1,2}`, cone radius 2), `ring4_d2_mixed`
(`X@0` → `{1,2}`, cone radius 2), `ring5_d2_mixed` (`X@0` → `{2}`, cone radius
2).  Bounded caps: `N <= 5`, `depth <= 3`, tested sites per circuit `<= 3`.

## 3. Theorem 2 — causal order from cone influence/commutation

**Definition (causal order from cone intersection).**  For integer `r >= 0`
and events `(x,t), (y,t') in Lambda x N_0`, define the future and past cones
```
  F(x,t)   = { (z,t'') : t'' >= t, d(x,z) <= r (t'' - t) },
  P(y,t')  = { (z,t'') : t'' <= t', d(y,z) <= r (t' - t'') }.
```
Define `(x,t) ≼_r (y,t')` iff `F(x,t) ∩ P(y,t') != empty` ("`x` at `t`
influences `y` at `t'`").  Define *dynamic influence* in a circuit prefix
`U_t`: `(x,0)` dynamically influences `(y,t)` iff there are local operators
`O_x` at `x`, `O_y` at `y` with `[phi_t(O_x), O_y] != 0` (equivalently
`[O_x, alpha_t(O_y)] != 0`, since
`[phi_t(O_x), O_y] = U_t [O_x, alpha_t(O_y)] U_t^dag`).

**Lemma 2.1 (cone/distance equivalence).**  For `t <= t'`,
`F(x,t) ∩ P(y,t') != empty` iff `d(x,y) <= r (t' - t)`; for `t > t'` the
intersection is empty.  Hence `(x,t) ≼_r (y,t')` iff `t <= t'` and
`d(x,y) <= r(t' - t)`.

*Proof.*  If `t > t'`, the time ranges `[t, infinity)` and `[0,t']` are
disjoint.  If `(z,t'') in F(x,t) ∩ P(y,t')` then `t <= t'' <= t'` and
`d(x,y) <= d(x,z)+d(z,y) <= r(t''-t)+r(t'-t'') = r(t'-t)`.  Conversely, if
`t <= t'` and `d(x,y) <= r(t'-t)`, then `(y,t') in F(x,t)` and
`(y,t') in P(y,t')` (distance 0 from itself), so the intersection is
nonempty.  `proved`.

**Lemma 2.2 (causal paths).**  For integer `r >= 0` on an interval, cycle, or
infinite path with integer sites, `(x,t) ≼_r (y,t')` iff there is a sequence
`x = x_0, x_1, ..., x_L = y` with `L = t'-t` and `d(x_i,x_{i+1}) <= r` for
all `i`.

*Proof.*  A path gives `d(x,y) <= sum_i d(x_i,x_{i+1}) <= r L` by the triangle
inequality.  Conversely, on an interval or line take a monotone shortest path
toward `y`, moving `min(r, remaining)` per step and staying once `y` is
reached; since `d(x,y) <= rL` this reaches `y` in at most `L <= ceil(d/r)`
steps and can stay for the remaining steps.  On a cycle choose a shortest arc
of length `d = d_ring(x,y) <= floor(N/2)` and the same monotone construction
along that arc; all sites stay in the declared cycle.  `proved`.

**Theorem 2 (partial order and cone properties).**  For every declared finite
or infinite lattice and every integer `r >= 0`, the relation `≼_r` on
`Lambda x N_0` is a partial order with:
1. **Reflexivity:** `(x,t) ≼_r (x,t)`.
2. **Transitivity:** `(x,t) ≼_r (y,t')` and `(y,t') ≼_r (z,t'')` imply
   `(x,t) ≼_r (z,t'')`.
3. **Antisymmetry:** `(x,t) ≼_r (y,t')` and `(y,t') ≼_r (x,t)` imply
   `(x,t) = (y,t')`.
4. **Cone closure:** `F(x,t) = { q : (x,t) ≼_r q }` is upward closed and
   `P(y,t') = { p : p ≼_r (y,t') }` is downward closed.
5. **Same-time spacelike incomparability:** for `x != y`, `(x,t)` and `(y,t)`
   are incomparable.
6. **Spacelike pairs:** for `t <= t'`, `(x,t)` and `(y,t')` are incomparable
   iff `d(x,y) > r(t' - t)`.

*Proof.*  (1) `d(x,x)=0 <= r*0` and `(x,t) in F(x,t) ∩ P(x,t)`.
(2) using Lemma 2.1 and the metric triangle inequality,
`d(x,z) <= d(x,y)+d(y,z) <= r(t'-t)+r(t''-t') = r(t''-t)` and
`t <= t' <= t''`.  (3) both directions give `t <= t'` and `t' <= t`, so
`t=t'`; Lemma 2.1 then gives `d(x,y) <= 0`, so `x=y`.  (4) immediate from the
definition of `F` and `P` (and equivalently from transitivity: if
`(x,t) ≼ q` and `q ≼ q'` then `(x,t) ≼ q'`).  (5) `d(x,y) > 0 = r*0` and
Lemma 2.1 gives neither direction.  (6) for `t <= t'`, the reverse direction
`(y,t') ≼ (x,t)` is impossible because `t' > t`, and Lemma 2.1 gives the
forward direction iff `d(x,y) <= r(t'-t)`.  `proved`.

**Theorem 2b (support implies causal order / spacelike commutativity).**  For
any circuit prefix `U_t` of radius `r`, any sites `x,y` with
`d(x,y) > r t` and any local operators `O_x` supported at `x`, `O_y` supported
at `y`, we have `[phi_t(O_x), O_y] = 0` (and `[O_x, alpha_t(O_y)] = 0`).
Hence dynamic influence implies `(x,0) ≼_r (y,t)`.

*Proof.*  By Theorem 1, `supp(phi_t(O_x)) ⊆ C_r({x},t)`.  Since
`y not in C_r({x},t)`, `phi_t(O_x)` acts trivially on site `y` and commutes
with every operator supported at `y` (Lemma 1.1).  The pullback statement is
the same with `U_t^dag O_y U_t`.  `proved`.

Note the converse is not claimed for every circuit: the identity/zero circuit
has no dynamic influence at any distance, while `SWAP` layers attain the
boundary `d = r t` (tightness witnesses in Section 2 and timelike commutator
witness in `data/results.json`).  This is the precise separation between the
structural order and a particular circuit's influence.

**Exact finite certificates (`causal_order`).**  Exhaustive checks on 5
declared finite configurations (`ring N=5,r=1,T=3`; `ring N=7,r=1,T=3`;
`ring N=5,r=2,T=2`; `open N=5,r=1,T=3`; `open N=6,r=2,T=2`): cone/distance
agreement over all point pairs, causal-path/distance agreement over all point
pairs, reflexivity, transitivity over all composable triples (500, 728, 290,
392, 282 composable pairs respectively), antisymmetry, same-time
incomparability, and upward closure of future cones: **35 exact checks, 0
failures**.  Sample instances: `ring5,r=1`: `(0,0) ≼ (1,1)` true,
`(0,0) ≼ (3,1)` false and `(3,1) ≼ (0,0)` false; `open5,r=1`:
`(0,0) ≼ (2,2)` true, `(0,0) ≼ (3,2)` false.

## 4. Theorem 3 — operational no-signaling for spacelike-disjoint regions

**Setting.**  Finite-dimensional Hilbert space `H = H_A ⊗ H_B ⊗ H_R` (tensor
factorization assumed as part of the quantum formalism).  A state is a density
operator `rho` (Hermitian, `Tr rho = 1`, positive).  A local operation on `B`
is a CPTP map `E_B(X) = sum_k K_k X K_k^dag` with
`sum_k K_k^dag K_k = I_B`; its extension is `E = I_{AR} ⊗ E_B`.  A POVM element
on `A` is an operator `M_A` with `0 <= M_A <= I_A`.

**Theorem 3 (operational no-signaling).**  For every state `rho` on
`H_A ⊗ H_B ⊗ H_R` and every local CPTP operation `E_B` on `B`:
```
  Tr_{BR}[(I_A ⊗ E_B)(rho)] = Tr_{BR}(rho) = rho_A,
  Tr[(M_A ⊗ I_{BR}) (I_A ⊗ E_B)(rho)] = Tr[(M_A ⊗ I_{BR}) rho]
      for every POVM element M_A on A.
```
Thus the reduced density matrix of `A` and every measurement probability on
`A` alone are unchanged by any local operation on `B`; only the `B` marginal
(and `B`-conditional joint statistics) may change.

**Proof (partial trace / trace preservation).**  Choose an orthonormal basis
`{|a>}` of `H_A` and write
`rho = sum_{a,a'} |a><a'| ⊗ rho_{aa'}^{(BR)}` with
`rho_{aa'}^{(BR)} = (<a| ⊗ I_{BR}) rho (|a'> ⊗ I_{BR})`.
By linearity and locality, `E(rho) = sum_{a,a'} |a><a'| ⊗ E_B(rho_{aa'})`.
For every operator `X` on `B R`,
`Tr_{BR}(E_B(X)) = sum_k Tr_{BR}(K_k X K_k^dag) = Tr_{BR}(X sum_k K_k^dag K_k) = Tr_{BR}(X)`
by cyclicity of the finite-dimensional trace and trace preservation.  Hence
`Tr_{BR}(E(rho)) = sum_{a,a'} |a><a'| Tr_{BR}(rho_{aa'}) = Tr_{BR}(rho)`.
For a POVM element `M_A`,
`Tr[(M_A ⊗ I_{BR}) E(rho)] = Tr[M_A Tr_{BR}(E(rho))] = Tr[M_A rho_A]`, which
is independent of `E_B`.  `proved`.

**Corollary 3.1 (commuting local unitaries).**  If the global unitary factors
as `U = U_A ⊗ U_B ⊗ U_R` (in particular a circuit layer of single-site/local
gates on pairwise disjoint regions), then:
- `[U_A ⊗ I_{BR}, I_A ⊗ U_B ⊗ I_R] = 0`;
- for every state, `rho_A` after `U` equals `U_A rho_A U_A^dag`, independent of
  `U_B` and `U_R`;
- applying `U_B` alone as a local operation on `B` leaves `rho_A` invariant
  (Theorem 3 with `E_B(.) = U_B . U_B^dag`).

*Proof.*  `U^dag (O_A ⊗ I) U = (U_A^dag O_A U_A) ⊗ I`; partial trace over `BR`
cancels `U_B` and `U_R` by cyclicity.  Disjoint local unitaries commute by
tensor-factor multiplication.  `proved`.

**Corollary 3.2 (dynamical spacelike no-signaling).**  Consider a circuit
`U_t` of radius `r`; suppose an operation `E_B` is performed at time 0 on a
region `B`, and `A` is measured at time `t >= 0` with
`d(A,B) > r t` (so every event in `B` at time 0 and every event in `A` at
time `t` are spacelike by Theorem 2).  Then for every local observable
`O_A` supported in `A`,
```
  Tr[ O_A U_t (I ⊗ E_B)(rho) U_t^dag ] = Tr[ O_A U_t rho U_t^dag ],
```
and consequently the reduced density matrix on `A` at time `t` is unchanged
by the operation on `B`.

*Proof.*  Write `E_B(X) = sum_k K_k X K_k^dag`.  Then
`Tr[O_A U_t (I ⊗ E_B)(rho) U_t^dag] = sum_k Tr[alpha_t(O_A) K_k rho K_k^dag]`
(where `K_k` acts as `K_k ⊗ I_A` at time 0 and `alpha_t(O_A) = U_t^dag O_A U_t`
is supported in `C_r(A,t)` by Theorem 1).  Since `B ∩ C_r(A,t) = empty`, every
`K_k` commutes with `alpha_t(O_A)`, so
`sum_k Tr[alpha_t(O_A) K_k rho K_k^dag] = Tr[alpha_t(O_A) (sum_k K_k^dag K_k) rho] = Tr[alpha_t(O_A) rho] = Tr[O_A U_t rho U_t^dag]`.
Equality of all local expectation values on `A` implies equality of reduced
density matrices (finite dimension, or directly by partial trace).  `proved`.

**Assumed vs derived.**  Assumed: finite-dimensional Hilbert tensor
factorization, density-operator states, CPTP local operations, trace
cyclicity.  Derived: invariance of `rho_A` and all `A`-POVM probabilities;
commutation of disjoint local unitaries; dynamical spacelike invariance for
local circuits.  No Born-rule derivation or Hilbert-semantics reconstruction is
claimed here (sibling `qm-hilbert-born` lane).

**Exact finite certificates (`no_signaling`, 454 exact checks, 0 failures).**
- 6 declared states (`bell_exact_2`, `phi_exact_2`, `mixed_2` on N=2;
  `ghz_exact_3`, `superp_exact_3`, `mixed_3` on N=3; exact Gaussian-rational
  amplitudes with norm `1`), 9 named channels on `B = {1}`, `A = {0}`:
  exact trace, Hermiticity, `rho_A` invariance, and invariance of all four
  declared A-POVM effects (`Z0,Z1,Xplus,Xminus`).  Witness confirms `rho_B`
  actually changes under `unitary_X` while `rho_A` is unchanged.
- Composed Kraus channels (`S` then amplitude damping, `X` then reset,
  mixture compositions) are exact CPTP and leave `rho_A` invariant.
- Commuting local unitaries on N=2 (`S@0, BSPLIT@1`) and N=3
  (`RHAD@0, X@1, BSPLIT@2`): full unitary equals exact tensor product, local
  unitaries commute exactly, `rho_A = U_A rho_A U_A^dag` and is independent of
  four choices of remote `U_B`.
- Dynamical spacelike checks: ring N=5 depth 1 (`B={0}` op at time 0,
  `A={3}` measured at time 1, `d=2 > r*t=1`) for two exact 5-qubit states and
  7 channels (unitaries and non-unitary channels applied as Kraus mixtures on
  pure states followed by exact circuit evolution): reduced state and `P(1)`
  exactly invariant; a timelike operation at site 2 inside the past cone
  changes the measured reduced state (witness true).  Open N=4 depth 2 circuit
  `open4_d2_b` (`B={0}` vs `A={3}`, `d=3 > 2`): invariant, timelike site 2
  witness true.

## 5. Counterexamples when gate locality fails (and superluminal witnesses)

The light-cone theorem and spacelike no-signaling depend on the gate-locality
hypothesis (gate diameter `<= r`).  Exact witnesses show that dropping it
allows support to leave the declared cone and allows signaling between
spacelike events:

1. **Nonlocal SWAP** `SWAP(0,3)` on ring `Z_5` with declared nearest-neighbour
   radius `r=1` (actual gate diameter `d_ring(0,3)=2`): forward support of
   `X_0` is exactly `{3}`, while `C_1({0},1) = {0,1,4}`; `{3}` is not
   contained in the cone.  Exact check `nonlocal_swap_support_violates...`.
2. **Nonlocal CNOT** `CNOT(0 -> 3)` on ring `Z_5`: forward support of `X_0` is
   `{0,3}`, not contained in `{0,1,4}`.  Same on open block N=4: `CNOT(0->3)`
   sends `supp(X_0)` to `{0,3}`, not contained in `C_1({0},1) = {0,1}`.
3. **Operational signaling witness.**  On ring `Z_5`, `B={3}` at time 0 and
   `A={0}` at time 1 have `d=2 > r*t=1` (spacelike in the declared `r=1`
   model).  Implementing `CNOT(3 -> 0)` (control 3, target 0) in the layer,
   initial state `(3|0> + 4i|bit3=1>)/5`, and a local `X_3` operation at time 0
   changes `P(bit0 = 1)` at time 1 from `16/25` (no operation) to `9/25`
   (after `X_3`), exact delta `-7/25`.  This is an exact superluminal-signaling
   witness: it would violate Theorem 3/Theorem 2b, and its existence reflects
   exactly the failure of gate locality.  For the local nearest-neighbour
   layer `(SWAP(1,2), SWAP(3,4), RHAD@0)` the same task gives `337/625` before
   and after `X_3` (exact invariance, `local_circuit_signals = false`).
4. **Exact spacelike commutator.**  Under the nonlocal `CNOT(3 -> 0)`,
   `phi_1(Z_0)` has support `{0,3}` and `[phi_1(Z_0), X_3] != 0` exactly; for
   the local circuit `[phi_1(Z_0), X_3] = 0` exactly.

These are structural/exact-model witnesses, not physical-energy or hardware
claims.

## 6. Evidence summary, reproducibility, caps

- Reproduce: `python3 -m experiments.round10_qca_nosignal.run_all` writes
  `data/results.json` and `manifest.json`; test:
  `python3 -m pytest -q tests/test_round10_qca_nosignal.py`.
- Exact totals: **1198 checks, 0 failures** across sections
  (`arithmetic_and_gates` 47, `light_cone_support` 357, `causal_order` 35,
  `spacelike_commutators` 266, `no_signaling` 454,
  `superluminal_counterexamples` 7, `composition` 32).
- All arithmetic is exact Gaussian rational `Q(i)`; no floats, no numerical
  tolerances, deterministic output.
- Bounded caps: exact matrix certificates `N <= 5`, `depth <= 3`; causal-order
  configs listed in `results.json model.caps`; finite scans are supporting
  evidence only, not asymptotic claims.  The general theorems are proved in
  Sections 2–4 for all finite `N` under the declared hypotheses.
- Composition checks (32 exact checks): structural forward/pullback support
  composition equals sequential propagation, exact unitary/operator
  composition on N=3, repeated QCA period cone chain and support bound, and
  composed channel CPTP/no-signaling.

## 7. Limitations and next step

- Exact matrix routines are `d=2` only; the proof applies to any finite `d`,
  but exact `d=4` coin/Dirac witnesses belong to the Dirac lane.
- Layers assume pairwise disjoint local gates; overlapping gate schedules need
  a different depth/radius accounting.  Only the declared finite exact gate
  set and channels are tested.
- No-signaling is conditional on the density-matrix/CPTP/tensor-factor axioms;
  structure, cost, and use are kept separate.  No continuum limit, asymptotic
  exponent, physical runtime, or physical energy claim is made.
- Next: hand the declared cones/causal order to `sr-discrete-boost` for
  lattice Lorentz/boost covariance checks, to `qca-model` for canonical QCA
  parameter alignment, and to `qm-hilbert-born` for axiomatic entropy/Born
  checks; extend `core.py` to `d=4` for `qca-dirac`.
