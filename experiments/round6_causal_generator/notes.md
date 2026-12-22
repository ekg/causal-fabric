# Round 6 lane 9 — Causal states, statistical complexity, and minimal stochastic generators

**Status labels:** proved, independently reproduced, numerically supported,
conjectural, refuted. All decisions in `experiments/round6_causal_generator/`
use exact `fractions.Fraction` arithmetic (ranks, stationary distributions,
factorization checks, entropy comparisons, finite word probabilities, and the
all-horizon observable-span certificate). Floating point appears only in fields
explicitly named `*_rounded` (display-only `math.log2`); no SVD or numerical
rank is used.

Lane files:

- `exact.py` — exact rational matrices, rank, minor witness, stationary solver,
  vector basis, and exact rational entropy comparison.
- `hmm.py` — finite edge-emitting HMMs, beliefs, future observable span,
  reachable/recurrent causal-state analysis, all-horizon equality certificate.
- `families.py` — the exact `q`-parameter uniform reset family and the lazy
  adapter for the Round-5B 2-vs-3 witness.
- `analysis.py` — first-order Markov causal-state characterization, pair-rank
  lower bound, stochastic factorization and reset-HMM construction.
- `checker.py` — exact verification and report builder.
- `run_experiments.py` — deterministic driver writing `results.json` and
  `manifest.json`.
- `claims.tsv`, `notes.md` — claim ledger and this write-up.
- `tests/test_round6_causal_generator.py` — exact test suite.

Reproduce from repository root:

```bash
python3 experiments/round6_causal_generator/run_experiments.py
python3 -m pytest -q tests/test_round6_causal_generator.py
```

Driver runtime on the development machine: about 0.96 s (includes exact checks
for `q=2..12`, belief analysis for `q=2..8`, and all-horizon certificates for
`q=3,4,5`). `results.json` SHA-256 at this commit:
`fb4da326950008a34293ac97359f670710feb63f8550c4777775d12ffd30798b`
(the driver records the current hash in `manifest.json`). No randomness, no
external data, bounded search only.

---

## 0. Short answer

For stationary finite-alphabet processes, causal-state count and statistical
complexity `C_mu` are **not** bounded by any function of the minimal state count
of a stochastic generator (edge-emitting HMM):

- **Theorem 3 (unbounded separation, proved).** For every integer `q >= 2`
  there is an explicit rational stationary first-order Markov process on `q`
  symbols with an exact **2-hidden-state** edge-emitting HMM generator, yet
  **exactly `q` causal states** and statistical complexity
  `C_mu = log_2 q` bits. Consequently:
  - causal-state count / minimal generator state count `= q/2 -> infinity`;
  - `C_mu - log_2(min generator states) = log_2 q - 1 -> infinity`;
  - causal persistent bits `ceil(log_2 q)` vs generator persistent bits `1`;
  - for `q >= 3`, `C_mu = log_2 q > 1` bit, which is at least the internal
    state entropy of **every** 2-state generator (and our explicit generator
    has hidden marginal `(1/2,1/2)`, entropy exactly 1 bit).
  Thus neither causal-state count nor `C_mu` can be upper-bounded by a function
  of minimal generator state count: at fixed minimal generator state count 2,
  both diverge without bound as `q` grows.
- **Exact characterization for stationary first-order Markov laws (Theorem 2,
  proved).** Let `P` be the strictly positive transition matrix of a stationary
  first-order Markov chain with stationary law `pi > 0`. Then:
  1. causal states are exactly the **distinct rows** of `P` (Theorem 1), so if
     all `q` rows are distinct, there are `q` causal states and
     `C_mu = H(pi)` (for our family `pi` is uniform, giving `log_2 q`);
  2. the minimum hidden-state count of an edge-emitting HMM generating the law
     is exactly the **stochastic factorization rank**
     `srank(P) = min{k : P = V M, V q x k and M k x q row-stochastic}`, with
     the ordinary rank lower bound `rank(P) <= srank(P)`;
  3. the epsilon-machine is an edge-HMM with one state per causal state, so
     always `min_HMM_states <= #causal_states` when the causal-state set is
     finite. The family above makes this gap unbounded and maximal.
- **2-vs-3 witness checked and extended (Proposition 4, independently
  reproduced).** The Round-5B lane-6 2-hidden/3-causal reset HMM is re-derived
  and verified with lane-9 exact code: its output process is first-order
  Markov with a rank-2 `3x3` transition matrix, 3 distinct rows, min generator
  state count 2 (rank lower bound `2` plus explicit 2-state HMM), and exact
  entropy comparison `C_mu = 0.662768... < 0.999571... = H(hidden)`. The new
  uniform `q=3` member has the **opposite** entropy ordering
  `C_mu = log_2 3 = 1.584963... > 1 = H(hidden)` at the same state counts
  `(min generator 2, causal 3)`. Both the state-count gap and both directions of
  entropy ordering occur between state-minimal generators and epsilon-machines.
- **Caveats (Section 7).** The separation is proved for stationary laws over
  the full positive support with semi-infinite-past causal states. Finite
  length-1 marginals are compatible with a 1-state iid generator; the lower
  bound uses the length-2 joint law. Starting from a nonstationary `delta_0`
  hidden law changes the finite-prefix law and adds a transient belief. The
  chosen initial prior `(1/2,1/2)` is itself a recurrent reset belief iff `q`
  is odd (reachable beliefs `q`) and is transient iff `q` is even (reachable
  beliefs `q+1`), while recurrent causal states are always `q`. A state-labelled
  Markov chain with one deterministic label per state needs at least `q` states
  to emit `q` symbols; the unbounded hidden-state compression is specific to
  HMMs with stochastic emissions (edge-emitting HMM / probabilistic automaton).
  No global entropy-minimality claim over all generator sizes is made.

---

## 1. Models, generator classes, and accounting units

### 1.1 Stationary first-order Markov laws

A finite alphabet `O = {0,...,q-1}` (or any finite `q`-set) carries a
row-stochastic transition matrix `P` and stationary law `pi` with `pi P = pi`
and `pi_o > 0` for all `o`. The process is `P(O_0=o_0,...,O_{L-1}=o_{L-1}) =
pi_{o_0} P_{o_0,o_1} ... P_{o_{L-2},o_{L-1}}`. Its joint length-2 matrix is
`J = diag(pi) P` (`J_{o,o'} = pi_o P_{o,o'}`); since `pi_o>0`, `rank(J) =
rank(P)`.

### 1.2 Generators compared

1. **Edge-emitting HMM** `(k, O, K, mu)`: `k` hidden states; exact rational
   `K[o][s][s'] = P(O_t=o, X_{t+1}=s' | X_t=s)`; row-stochastic over `(o,s')`;
   `P(w) = mu K[w_0] ... K[w_{L-1}] 1`.
2. **State-emitting HMM** `(k, O, Q, E, mu)`: hidden Markov chain `Q` and
   per-state emission distributions `E[s,o]`; at time `t`, emit `o` from `X_t`
   with `E[X_t,o]` and transition `Q`. This class is mentioned only for the
   lower bound; the separating constructions are edge-emitting HMMs.
3. **State-labelled Markov chain with deterministic labels:** one label per
   state, `O_t = L(X_t)`; this is a subclass of state-emitting HMMs with
   deterministic `E` rows.
4. **Causal-state / epsilon-machine presentation:** causal states are
   equivalence classes of pasts (or beliefs) with identical full future output
   laws; for finite causal-state sets the epsilon-machine is an edge-emitting
   HMM with one state per causal state (transition probabilities
   `P(O_t=o, next causal state | current causal state)` are well-defined from
   the future law). `C_mu = H[causal state]` is a separate entropy unit, never
   identified with persistent bits `ceil(log_2 #states)`.

Cost units used here are **state count** (`k` hidden states / causal states),
**persistent bits** `ceil(log_2 count)` where explicitly stated, and **state
entropy** in bits `H[state]` or `C_mu`. Transition-table and encoder storage
are not included (Round 4/5 showed accounting choices can erase persistent-bit
gains); no physical-energy claim is made.

---

## 2. Theorem 1 — Exact causal states of a stationary first-order Markov chain (proved)

**Lemma 1.** Let `(O_t)` be a stationary first-order Markov process on finite
`O` with transition matrix `P`, stationary law `pi` with `pi_o > 0` for all
`o`, and row vectors `p_o = P_{o,.}`. Then two histories `h`, `h'` ending in
symbols `o`, `o'` have identical future output laws for every finite horizon
if and only if `p_o = p_{o'}`. Consequently:

1. the causal states are in bijection with the **distinct rows** of `P`;
2. if the number of distinct rows is `r`, with row classes
   `R_1,...,R_r` and class masses `pi(R_j) = sum_{o in R_j} pi_o`, then
   `C_mu = H(pi(R_1),...,pi(R_r))`;
3. if all `q` rows are distinct, the causal-state count is `q` and
   `C_mu = H(pi)`. In particular, for uniform `pi = (1/q,...,1/q)`,
   `C_mu = log_2 q` bits and persistent bits `ceil(log_2 q)`.

**Proof.** For a history `h = (... , o)` with at least one symbol, the
one-step conditional law is `P(O_t = x | h) = P_{o,x}` by the first-order
Markov property, so identical rows give identical one-step laws and, by
induction on the same transition matrix, identical laws for every future word
length. Conversely `p_o != p_{o'}` distinguishes the two histories already at
future length 1. The stationary mass of the causal class represented by last
symbol `o` is `pi_o`; grouping equal rows sums `pi` over the class. QED.

The lane implementation `analysis.first_order_causal_analysis` computes this
partition exactly and enforces positive stationary support (raising on a zero
entry, where the stationary law restricts to the support and transient symbols
would require a separate convention).

---

## 3. Theorem 2 — Generator bounds and exact stochastic-rank characterization (proved)

**Theorem 2.** Let `(O_t)` be a stationary first-order Markov process on `q`
symbols with transition matrix `P`, stationary law `pi > 0`, and joint pair
matrix `J = diag(pi) P`. Let `k` be the hidden-state count of a finite
homogeneous stochastic generator of any of the following classes: edge-emitting
HMM, state-emitting HMM, or state-labelled Markov chain with deterministic
labels. Then:

1. **Rank lower bound.** `k >= rank(J) = rank(P)`. For edge-emitting HMMs,
   `J_{o,o'} = mu K[o] K[o'] 1 = (mu K[o]) (K[o'] 1)`, a product of a `q x k`
   and a `k x q` matrix, so `rank(J) <= k`. For state-emitting HMMs,
   `J = E^T diag(rho) Q E` for hidden stationary law `rho`, hidden transition
   `Q`, emission `k x q` matrix `E`, again `rank(J) <= k`. A deterministic-label
   chain is the special case of one-hot `E` rows. Since `pi_o>0`,
   `(diag(pi) P)` has the same rank as `P`.
2. **Stochastic-factorization upper bound.** Suppose
   `P = V M` with `V` a `q x k` row-stochastic matrix and `M` a `k x q`
   row-stochastic matrix. Then the `k`-hidden-state reset edge-HMM
   `K[o][s][s'] = M_{s,o} V_{o,s'}` with initial hidden law `mu = pi V`
   generates the process exactly for all finite words: `mu M = pi V M = pi P =
   pi` gives the stationary first symbol law, and after observing `o` the hidden
   state resets to row `V_{o,.}`, so the next symbol law is
   `V_{o,.} M = P_{o,.}`; induction gives every finite word. Define the
   **stochastic factorization rank**
   `srank(P) = min{k : P = V M, V and M row-stochastic}`. Then
   `min_edge-HMM_states <= srank(P) <= q` (the trivial factorization
   `V = I_q, M = P` gives `k=q`).
3. **Exact characterization for edge-emitting HMMs.** Conversely, any
   `k`-state edge-emitting HMM generating the process yields a stochastic
   factorization of `P` with inner dimension `k`: set
   `A_{o,s} = (mu K[o])_s / pi_o` (a probability distribution over hidden state
   `X_1` given `O_0=o`, since its entries sum to
   `P(O_0=o)/pi_o = 1`) and `M_{s,o'} = (K[o'] 1)_s` (a probability
   distribution over emitted symbol `o'` given hidden state `s`). Then
   `P_{o,o'} = J_{o,o'}/pi_o = sum_s A_{o,s} M_{s,o'}`. Hence
   `srank(P) <= k`. Combining with (2),
   `min_edge-HMM_states = srank(P)` exactly. The same factorization argument
   shows every state-emitting HMM also has `k >= srank(P)`, though the reset
   HMM exhibited by a factorization is edge-emitting; we do not claim
   `min_edge = min_state-emitting` in general.
4. **Comparison with causal states.** If the causal-state set is finite, the
   epsilon-machine is an edge-emitting HMM with `C` states, so
   `min_edge-HMM_states <= C`. Also `rank(P) <= #distinct rows(P)` because the
   row space is spanned by the distinct rows, and `C_mu <= log_2 C` (Shannon
   entropy of a distribution on `C` states). Thus the general ordering is
   `rank(P) <= srank(P) = min_HMM_states <= C`, while `C_mu` can be as large as
   `log_2 C`. None of these inequalities bounds `C` or `C_mu` by a function of
   `srank(P)`.

**Proof status:** all four parts are proved above; the lower bound is the
classical Hankel/pair-matrix rank argument specialized to first-order Markov
laws, and the reset construction is elementary. Exact finite checks are in
Section 5/6.

**Lemma 1 + Theorem 2 for our family.** The uniform family below has `P` with
`q` distinct rows, `rank(P)=2`, and an explicit `V,M` factorization with
`k=2`; hence causal count `q`, `C_mu=log_2 q`, and exact
`min_edge-HMM_states = srank(P) = 2`.

---

## 4. Theorem 3 — Explicit uniform reset family and unbounded separation (proved)

For every integer `q >= 2` define:

- output alphabet `O_q = {0,...,q-1}`, hidden states `S = {0,1}`;
- emission distributions (`o = 0,...,q-1`):

  ```
  m_0(o) = 2(o+1) / (q(q+1)),      m_1(o) = 2(q-o) / (q(q+1));
  ```

- reset posteriors (distribution over next hidden state after emitting `o`):

  ```
  v_o = (a_o, 1-a_o),   a_o = (o+1)/(q+1),   1-a_o = (q-o)/(q+1);
  ```

- matrices `V` (`q x 2`, rows `v_o`) and `M` (`2 x q`, rows `m_0,m_1`);
- transition matrix `P = V M`, with the closed form

  ```
  P_{o,o'} = 2 [ (o+1)(o'+1) + (q-o)(q-o') ] / (q (q+1)^2);
  ```

- edge-emitting HMM with `k=2` hidden states, symbols `O_q`, initial hidden
  law `mu = (1/2, 1/2)`, and kernels

  ```
  K[o][s][s'] = m_s(o) v_o(s'),     s,s' in {0,1};
  ```

- observed q-state chain generator: hidden states `O_q`, deterministic
  emission of the current symbol, transition `P`, initial law uniform.

**Theorem 3.** For every `q >= 2` the following hold, with all quantities
exact rational:

1. **Valid distributions and factorization.** `m_0`, `m_1` are strictly
   positive probability vectors; `v_o` are strictly interior, pairwise distinct
   probability vectors with `sum_o a_o = q/2`; `P = V M` is strictly positive,
   row-stochastic and column-stochastic, hence `pi = (1/q,...,1/q)` is its
   unique stationary law.
2. **Rank 2 and distinct rows.** `rank(V)=2` (rows `v_0,v_1` have determinant
   `-1/(q+1) != 0`), `rank(M)=2` (`m_0 != m_1` with equal total mass are
   linearly independent), and `V` has full column rank, so
   `rank(P) = rank(VM) = rank(M) = 2`. All `q` rows of `P` are distinct:
   row `o - row o'' = (a_o - a_{o''})(m_0 - m_1) != 0` for `o != o''`.
   Therefore `rank(J)=2` for `J = diag(pi) P`.
3. **Exact 2-state generator.** Starting from `mu=(1/2,1/2)`:
   `mu M = (m_0+m_1)/2 = (1/q,...,1/q)` because
   `m_0(o)+m_1(o)=2/q`; after any history ending in `o`, the next hidden state
   is exactly `X_{t+1} ~ v_o`, independent of earlier history, so the next
   symbol law is `v_o M = row P_o`. By induction the output law equals the
   stationary first-order Markov chain with transition `P` and initial `uniform`
   for every finite word length. The hidden transition matrix is
   `Q_hidden = M V`, with unique stationary law `(1/2,1/2)`
   (`(1/2,1/2) M = uniform`, `uniform V = (1/2,1/2)`), so the hidden marginal
   is `(1/2,1/2)` at every time and its internal entropy is exactly 1 bit.
4. **Exact causal-state count and `C_mu`.** By Lemma 1, the `q` distinct rows
   of `P` are exactly `q` causal states with stationary masses `1/q` each, so
   `#causal_states = q` and `C_mu = H(1/q,...,1/q) = log_2 q` bits. Persistent
   bits are `ceil(log_2 q)` for the epsilon-machine vs `1` for the generator.
5. **Exact minimal generator state count = 2.** Theorem 2(1) gives
   `k >= rank(P) = 2` for every edge-emitting HMM, state-emitting HMM, or
   deterministic-label Markov chain; the explicit 2-state reset HMM gives
   `k <= 2`. Hence `min_edge-HMM_states = srank(P) = 2` exactly.
6. **Unbounded separation.** Since `q` is an arbitrary integer `>= 2`:
   - `q / 2`, `q - 2`, `ceil(log_2 q) - 1`, `C_mu / log_2(2) = log_2 q`, and
     `C_mu - log_2(2) = log_2 q - 1` all diverge as `q -> infinity`;
   - for every `q >= 3`, `C_mu = log_2 q > 1` bit; every 2-state generator has
     hidden-state entropy at most `log_2 2 = 1` bit (and our explicit generator
     attains 1), so `C_mu` is strictly larger than the hidden-state entropy of
     every state-minimal generator and the gap is unbounded;
   - no function `f` of the minimal generator state count can upper-bound the
     causal-state count or `C_mu`, because the minimal state count is the
     constant `2` while `q` and `log_2 q` diverge (in particular the causal
     count is `2^{C_mu}`, exponential in `C_mu`, at fixed generator size 2);
   - conversely the general inequality `min_HMM_states <= #causal_states`
     holds, so this is the maximal unbounded gap in that direction.
7. **q=2 boundary.** At `q=2`, no separation occurs: causal count = min
   generator count = 2 and `C_mu = 1` bit = hidden entropy. Thus `q=3` is the
   smallest member with a strict separation (`3` vs `2`, `log_2 3 > 1`).

**Proof status:** proved; every identity is also checked exactly for
`q = 2..12` in `results.json` (`family_rows`) and parametrized tests.

---

## 5. Proposition 4 — Extend/check the 2-vs-3 witness (independently reproduced)

### 5.1 Round-5B reset witness rechecked in lane-9 code

The Round-5B lane-6 fixture (`experiments/r5b_causal_stochastic/fixtures.py`)
is an edge-emitting HMM with 2 hidden states, 3 symbols `(A,B,C)`, emission
rows `m_0=(1/20,9/10,1/20)`, `m_1=(1/20,17/20,1/10)` and reset posteriors
`v_A=(0,1)`, `v_B=(1/2,1/2)`, `v_C=(1,0)`. Using only these constants, lane-9
code constructs `P=V M`:

```
row A: (1/20, 17/20, 1/10)
row B: (1/20, 7/8,   3/40)
row C: (1/20, 9/10,  1/20)
```

and verifies exactly:

- `P` is strictly positive row-stochastic; unique stationary law is
  `pi = (1/20, 359/410, 61/820)`, matching Round-5B causal masses;
- `rank(P)=2`, `rank(J)=2`, 3 distinct rows;
- causal-state count = 3 (both by Lemma 1 and by lane-9 generic belief
  reachability: 4 reachable beliefs including the transient hidden prior,
  3 recurrent causal states; observable span dim 2);
- min generator state count = 2: rank lower bound 2 plus explicit 2-state HMM;
- exact entropy comparison `C_mu = H(1/20,359/410,61/820) <
  H(21/41,20/41) = H(hidden)` (`entropy_cmp = -1`), rounded display values
  `0.662768204...` vs `0.999570839...` bits;
- all-horizon equality of the 2-state reset HMM and the 3-state observed Markov
  chain (`span_dim=3`), plus exact length-2 non-iid witness
  `P(A,B)=17/400 != (1/20)(359/410)=359/8200`.

Thus the Round-5B 2-vs-3 witness is not an isolated accident: its output
process is a rank-2 first-order Markov chain and its minimality `2` follows
from the general rank bound.

### 5.2 New uniform 2-vs-3 witness with opposite entropy ordering

The `q=3` member of Theorem 3 has exactly:

```
m_0 = (1/6, 1/3, 1/2),   m_1 = (1/2, 1/3, 1/6),
v_0 = (1/4,3/4), v_1=(1/2,1/2), v_2=(3/4,1/4),
P = [[5/12,1/3,1/4],
     [1/3, 1/3,1/3],
     [1/4, 1/3,5/12]],
pi = (1/3,1/3,1/3).
```

It has min generator state count 2 and causal-state count 3, but now
`C_mu = log_2 3 = 1.5849625... > 1 = H(hidden)` exactly. The two
2-vs-3 witnesses therefore show both possible entropy orderings between a
state-minimal 2-state generator and the 3-state epsilon-machine:

| process | min generator states | causal states | hidden entropy | `C_mu` | exact comparison |
|---|---:|---:|---:|---:|---|
| Round-5B reset (`q=3` skew) | 2 | 3 | `H(21/41,20/41)=0.999571...` | `0.662768...` | `C_mu < H_hidden` |
| uniform reset (`q=3`) | 2 | 3 | `1` bit | `log_2 3=1.584963...` | `C_mu > H_hidden` |

No contradiction with Shalizi–Crutchfield Theorem 2 / Refinement Lemma: both
hidden-state processes are non-prescient generators, not functions of the past;
among prescient rivals causal states remain entropy- and state-minimal (Round
5B lane 6 Theorem 2).

---

## 6. Exact verification, certificates, and bounded checks

### 6.1 Exact rational arithmetic and entropy certificates

- All ranks are exact Gauss-Jordan ranks over `Q`; additionally a nonzero
  `2 x 2` minor of `P` is extracted for every `q=2..12` as an explicit
  rank-`>=2` witness; `rank(P)<=2` follows from the explicit factorization
  `P=VM` and `rank(M)=2` (verified separately).
- Stationary laws are solved exactly and independently checked against
  `pi P = pi`; for the family P is strictly positive so the stationary law is
  unique. The hidden chain `Q_hidden = M V` has exact stationary law
  `(1/2,1/2)`.
- Entropy comparisons use the exact identity `2^{D H(p)} = prod_i (D/a_i)^{a_i}`
  for rational `p_i = a_i/D`: e.g. `entropy_cmp(uniform q, uniform q+1) = -1`
  for every `q=2..11` (exact monotonicity checks), `entropy_cmp(uniform q,
  (1/2,1/2)) = 0` at `q=2` and `+1` for `q=3..12`, and
  `entropy_cmp(pi_round5b, hidden_round5b) = -1`. Rounded bits are display-only.
- All finite-word probabilities, kernel row sums, factorization identities, and
  pair-law equalities are exact rational checks.

### 6.2 All-horizon process equality certificates

For `q=3,4,5` the 2-state reset HMM and the q-state observed Markov chain are
compared by the disjoint-union observable-span certificate
`processes_equal_all_horizons`: `delta = (initial_1, -initial_2)` must be
orthogonal to the finite rational basis spanning `{f_w}`; the returned equality
is `True` with exact span dimensions `3, 4, 5`. This is a certificate for **all
finite words**, not a finite-prefix fit. As corroboration, exact word
distributions agree for all words of lengths `1..3` (0 mismatches at `q=3,4,5`);
the proof for all `q` is the conditional-law induction in Theorem 3(3).

### 6.3 Bounded exact checks (`results.json`)

- `family_rows`: `q=2..12` (11 members), all exact identities true:
  emission/posterior positivity and normalization, `P=VM` and closed form,
  row/column sums 1, positive P, `rank(V)=rank(M)=rank(P)=rank(J)=2`,
  nonzero minor, q distinct rows, unique uniform stationary, hidden stationary
  `(1/2,1/2)`, reset HMM validation, pair-law match from reset and observed
  chain, first-order causal count/masses, min generator bounds `2/2/2`, and
  exact `C_mu` vs 1-bit comparisons.
- `belief_rows`: `q=2..8`, all checks true. Reachable beliefs are `q+1` for even
  `q` (initial prior `(1/2,1/2)` transient with stationary weight 0) and `q`
  for odd `q` (prior equals the middle reset belief `v_{(q-1)/2}` with weight
  `1/q`); recurrent beliefs and causal states are always `q` with uniform
  masses `1/q`; observable span dimension is 2.
- `equality_rows`: `q=3,4,5`; all-horizon equal true, finite prefix mismatches 0.
- `round5b_2_vs_3_witness`: all exact rechecks true (see Section 5.1).
- `caveats`: delta_0 reports, iid length-1 vs length-2 witness, state-labelled
  chain lower bound, trivial q-state factorization check; all pass.
- `entropy_monotonicity`: exact `C_mu(q) < C_mu(q+1)` comparisons all `-1` for
  `q=2..11`.

Test suite: **43 tests pass** in about 1.7 s, covering all family identities,
rank/factorization theorems, unbounded separation, entropy orderings, all-horizon
certificates, belief parity/transient caveats, iid length-1 vs length-2 lower
bound, state-labelled caveat, Round-5B witness recheck, and results/manifest
SHA-256 consistency.

---

## 7. Stationary / initial-support / finite-prefix caveats

1. **Stationary law vs finite prefix.** The causal-state count `q` and
   `C_mu=log_2 q` are for the stationary process (semi-infinite past, full
   future law). If only length-1 marginals are required, a 1-state iid HMM with
   uniform emission matches the stationary length-1 marginal of any `q` family
   member exactly (`length1_total_abs_mismatch = 0` for `q=3`), but fails the
   length-2 pair law (`P(0,0)=5/36 != 1/9` for `q=3`, 4 pair mismatches). The
   rank lower bound uses the length-2 joint distribution `J=diag(pi)P`; matching
   only one symbol time does not force 2 hidden states. All-horizon equality for
   the constructed generator is proved in Theorem 3(3) and certified by the
   finite observable-span method for `q=3,4,5`; finite word-distribution checks
   of bounded length are corroboration, not the proof.
2. **Stationary initial hidden law vs transient initial belief.** The family's
   initial hidden law `mu=(1/2,1/2)` is the stationary hidden law and makes the
   output stationary from `t=0`. The stationary causal states are the `q`
   recurrent reset beliefs `v_o`. Because `a_o=(o+1)/(q+1)`:
   - `q` odd: `mu = v_{(q-1)/2}` is itself a recurrent reset belief (stationary
     weight `1/q`); reachable beliefs = `q`, no transient state;
   - `q` even: `mu` is not equal to any `v_o`; reachable beliefs = `q+1` with
     `mu` transient (stationary weight 0), recurrent/causal count still `q`.
   Thus a finite-prefix or reachable-belief convention that counts transient
   initial states gives `q+1` for even `q` and `q` for odd `q`, while the
   stationary causal-state count is `q` in both cases.
3. **Nonstationary initial support (`delta_0`).** Starting from hidden
   `delta_0` instead of `(1/2,1/2)` makes `O_0` marginal `m_0 != uniform` (for
   `q=3`, `(1/6,1/3,1/2)`), so the output process is not stationary and the
   finite-prefix law changes; reachable beliefs become `q+1` (`delta_0` plus the
   `q` reset beliefs) for both parities, while recurrent causal states remain
   `q` under the positive full kernels. The stationary/initial-support
   declaration must therefore be fixed before comparing costs; this is the
   stochastic analogue of the distributional-context law dependence in Round 5B
   lane 6.
4. **Positive stationary support / zero-probability symbols.** Lemma 1 and
   Theorem 2 assume `pi_o > 0` for every symbol. The lane's
   `first_order_causal_analysis` raises `ValueError` on zero stationary entries
   rather than silently merging or dropping unreachable symbols. If a symbol is
   removed from the support, causal rows, transition rank, and factorization
   rank can all change; no claim is made about restricted-support processes
   without re-running the analysis on the restricted kernel.
5. **Generator class caveat.** The unbounded separation is for edge-emitting
   HMMs (hidden states with stochastic emissions, also called probabilistic
   automatons) and holds against any HMM/state-emitting/deterministic-label
   generator for the lower bound `k>=rank(P)`. For a **state-labelled Markov
   chain with deterministic state labels**, emitting `q` distinct symbols with
   positive probability requires at least `q` states (each state carries one
   label); the q-state observed chain attains `q`. Thus in that restricted
   class the minimum is `q`, equal to the causal count for our family, and the
   exponential hidden-state compression disappears. This class dependence is
   stated explicitly; no claim is made that standard state-emitting HMMs with
   stochastic emissions attain `2` hidden states (only the rank lower bound and
   factorization `k>=srank` are proved for them).
6. **Persistent bits vs entropy vs table accounting.** `ceil(log_2 q)` and
   `log_2 q` are different units and coincide only when `q` is a power of two;
   both are separated from the 1-bit generator bound here. No transition-table,
   encoder, or runtime accounting is included; results are about state count and
   state entropy only.
7. **No global entropy-minimality claim.** For `q>=3`, every **2-state**
   generator has hidden entropy `<= 1 < C_mu=log_2 q`; the explicit 2-state
   generator has hidden marginal `(1/2,1/2)` and entropy exactly 1. We do not
   claim that among all generator sizes a larger HMM cannot have hidden entropy
   below `C_mu` (a non-prescient construction might); the proved claims are the
   state-count minimum 2, causal count `q`, `C_mu=log_2 q`, and the entropy
   bound for state-minimal (2-state) generators.
8. **Prior-art and novelty boundary.** Causal-state/epsilon-machine definitions
   and prescient-rival entropy minimality are Shalizi–Crutchfield 2001 (inherited
   Round-3 R3-S11; Round-5B lane 6). Ordinary rank/Hankel lower bounds on finite
   hidden-state Markov generators are classical realization/rank theory; the
   reset HMM construction and first-order Markov stochastic-rank identity are
   elementary linear algebra. The lane-local contribution is the explicit exact
   rational unbounded family, the exact `srank` characterization for stationary
   first-order Markov laws, the opposite entropy-ordering 2-vs-3 pair, exact
   rank/minimality certificates, and the associated support/initial/finite-prefix
   caveats. Fresh bibliographic audit is left to the Round-6 adversarial/source
   lane; no claim of first-of-kind is made.

---

## 8. Open risks / questions

1. **General-process exact characterization.** Theorem 2 gives exact
   `min_edge-HMM_states = srank(P)` only for stationary first-order Markov
   laws. For general finite processes, the exact minimum is a nonnegative/
   stochastic realization problem (Hankel/rank lower bound plus stochastic
   factorization constraints); we only claim the general inequalities
   `rank(H) <= k_min <= #causal_states` and the unbounded family.
2. **State-emitting HMM minimum for the family.** We prove `k >= 2` and exhibit
   an edge-emitting 2-state generator; whether a standard state-emitting HMM
   with 2 states can generate the family is not needed for the lane's
   edge-HMM separation and is not resolved (for deterministic-state-labelled
   chains the minimum is `q`).
3. **Finite-prefix / layered causal-state counts.** Only stationary causal
   states (`q`) and reachable beliefs (`q` or `q+1` depending on parity and
   initial law) are proved/counted. Layered finite-horizon or free-clock
   presentations may have different counts (outside this lane's scope; related to
   Round-6 lane 1).
4. **Table/encoder accounting.** State count and state entropy are separate from
   full transition-table storage; adding per-symbol transition tables could
   change persistent-bit totals as in Round 4/5.
5. **Bounded verification range.** Exact identities are verified for `q=2..12`
   (family), belief analysis `q=2..8`, and all-horizon equality certificates
   `q=3,4,5`; the parameterized proofs cover all `q>=2`, and the finite checks
   are corroboration rather than the proof.
