# Round 5B lane 6 — Causal states, computational mechanics and stochastic contextual realization

**Status labels:** proved, independently reproduced, numerically supported,
conjectural, refuted. All computations in `experiments/r5b_causal_stochastic/`
use exact `fractions.Fraction` rational arithmetic for every decision
(stationary distributions, span bases, lumpability tests, word probabilities,
entropy comparisons). Floating point appears only in fields named `*_rounded`
or reported below as "rounded/display only"; no SVD or numerical rank is used.
Claims are in `experiments/r5b_causal_stochastic/claims.tsv`; machine-readable
outputs and the hash are in `results.json` and `manifest.json`.

Lane files:

- `exact_rational.py` — exact rational matrices, stationary solver, vector
  basis, exact entropy comparison (including rational-weighted entropy sums).
- `markov.py` — labelled Markov chains, strong/weak lumpability, coarsest
  strong lumping / probabilistic bisimulation, label-respecting exact and
  uniform causal-abstraction wrappers, trace observable span, input-driven
  chains with i.i.d. environment laws, exact minimizer enumeration.
- `hmm.py` — edge-emitting HMMs, exact word distributions, belief updates,
  exact future observable span, causal-state analysis, epsilon-machine
  extraction, all-horizon process-equality certificate.
- `fixtures.py` — the exact rational fixtures used below.
- `checker.py` — independent brute-force checks, bounded history Markov check,
  exhaustive small-chain scan, report assembly.
- `run_experiments.py` — deterministic driver writing `results.json` and
  `manifest.json`.
- `claims.tsv`, `notes.md` — this ledger and write-up.
- `tests/test_r5b_causal_stochastic.py` — exact test suite.

Reproduce from repository root:

```bash
python3 experiments/r5b_causal_stochastic/run_experiments.py
python3 -m pytest -q tests/test_r5b_causal_stochastic.py
```

Runtime on the development machine: driver about 3.6 s (includes a 216-chain
exhaustive scan), test suite about 4 s.  `results.json` SHA-256:
`71ea5f54129f35eff7b3f968ee037214025a19232fc5e467f0697223046dda63` (the
driver records the current hash in `manifest.json`).

---

## 0. Short answer

1. **Distributional contextual cost collapses exactly as in Round 4.** For a
   fixed stochastic declaration (interface, stochastic context/environment law,
   initial law, horizon, observation map) and an *intrinsic* replacement class
   of finite stochastic transducers/HMMs, feasible replacements depend only on
   the E-restricted external output law; hence minimum state count, minimum
   persistent bits and minimum internal entropy over that intrinsic class are
   functions of the restricted law (Theorem 1). This is the stochastic
   counterpart of the Round-4 response-equality collapse and is definitional
   once the quantifiers are fixed.
2. **Within the class of prescient rivals that are functions of the past,
   causal states minimize both statistical complexity `C_mu` and state count.**
   For finite causal-state sets this follows from strict concavity of entropy
   (mixture of distinct future distributions strictly raises conditional
   entropy); it is the finite-state shadow of Shalizi–Crutchfield Theorem 2 and
   the Refinement Lemma. Therefore state-count and entropy minimization do not
   diverge inside that class (Theorem 2).
3. **They do diverge across exact generative HMMs, and the causal-state
   epsilon-machine is not state-count minimal among generators.** An exact
   rational 2-hidden-state edge-emitting HMM generates a stationary 3-symbol
   process with 3 recurrent causal states, so minimum generative HMM state
   count is 2 (a 1-state HMM must emit i.i.d. symbols, refuted by an exact
   length-2 witness) while causal-state count is 3. For the same process,
   `C_mu = H(1/20, 359/410, 61/820) = 0.662768204...` bits (rounded) is
   strictly *less* than the 2-state hidden-state entropy
   `H(21/41, 20/41) = 0.999570839...` bits (rounded), certified by an exact
   rational comparison. Thus the 2-state model has fewer states but higher
   internal entropy; the 3-state causal-state model has more states but lower
   entropy. There is no contradiction with Shalizi–Crutchfield because the
   2-state hidden state is not a function of the past / prescient rival
   (Counterexample 1).
4. **Probabilistic bisimulation is strictly finer than trace-law equivalence
   even for finite rational labelled Markov chains.** A 5-state exact rational
   chain has states 2 and 3 with identical trace distributions for all finite
   words (certified by a finite observable span of dimension 3), while its
   coarsest probabilistic bisimulation is discrete (5 blocks; brute-forced
   over all 10 label-respecting partitions). Merging states 2 and 3 yields an
   exact 4-state chain with the same output law for all finite words from
   every state, while the merge block is not strongly lumpable. Thus exact
   distributional minimization can be strictly smaller than the
   bisimulation/lumping quotient (Counterexample 2).
5. **Exact versus uniform causal abstraction is weak versus strong lumpability
   for Markov chains, and distributional context changes the minimizer.**
   A uniform abstraction (one macro kernel working for every initial law,
   Beckers–Halpern uniform-transformation analog) is exactly label-respecting
   strong lumpability / probabilistic bisimulation; an exact abstraction for a
   fixed initial law is weak lumpability under that law (Theorem 3). For a
   3-state input-driven rational chain with labels `(A,A,C)`:
   - i.i.d. balanced input law `p = 1/2`: `{(0,1),(2)}` is strongly lumpable,
     uniform minimizer = 2 blocks with `Q = [[3/4,1/4],[1,0]]`;
   - `p = 0` or `p = 1`: the same partition is not strongly lumpable, and the
     coarsest strong/bisimulation quotient is discrete (3 blocks);
   - but at `p = 0` with initial law `(1/2,1/2,0)` (or uniform/stationary) the
     same 2-block partition is weakly lumpable with the same `Q`, giving an
     exact 2-block abstraction strictly coarser than the uniform minimum;
     with initial law `delta_0` it is not weakly lumpable (exact bounded
     history witness: conditional next-block rows `[1/2,1/2]` vs
     `[3/4,1/4]`), and the minimum weak quotient is 3 blocks
     (Counterexample 3).
   Hence both the input law (distributional environment) and the initial law
   change strict/lumpable minimizers; the uniform minimizer is law-independent,
   the exact minimizer is law-dependent.

No asymptotic claim is made from these small exact models. Prior-art boundary
is in §8.

---

## 1. Models, interface, cost units, allowed operations

### 1.1 Labelled Markov chains

A finite **labelled Markov chain** is `(S, P, L, pi)` with `S = {0,...,n-1}`,
row-stochastic rational `P`, observable label `L(s)` at each time step, and
initial law `pi` on `S`. The block process of a partition
`Lambda = {B_1,...,B_m}` (with `L` constant on blocks) is
`Y_t = Lambda(X_t)`; the macro chain has initial law `Lambda_* pi` and kernel
`Q(b,b') = P(s in b, b')` when this is independent of `s in b`.

### 1.2 Edge-emitting HMM and causal states

An **edge-emitting HMM** is `(S, O, K, mu)` with exact rational
`K[o][s,s'] = P(O_t = o, X_{t+1} = s' | X_t = s)`, so
`sum_{o,s'} K[o][s,s'] = 1`. Then
`P(O_0...O_{L-1} = w) = mu K[w_0]...K[w_{L-1}] 1`. A **belief** `b` is a
distribution over `X_t` before emitting `O_t`; updating on `o` gives
`b' proportional to b K[o]` over `X_{t+1}`.

For a stationary process with finite recurrent belief set, two beliefs are
**causal-state equivalent** iff they give identical future output laws for all
finite words. Because `P(w | b) = b . f_w` with `f_empty = 1` and
`f_{o w} = K[o] f_w`, this is decided exactly by the finite observable span
`span{f_w}` (dimension at most `n`). The equivalence classes of recurrent
beliefs are the **causal states**; their stationary masses `p_c` define the
**statistical complexity** `C_mu = H[causal state] = -sum_c p_c log2 p_c`
bits. Persistent memory bits `ceil(log2 #classes)` are a separate unit and
are not identified with `C_mu`.

**Transient vs stationary belief.** The belief set reachable from the initial
hidden law includes the initial prior at time 0; a stationary process is
described by semi-infinite pasts, so only recurrent beliefs with positive
stationary mass are stationary causal states. In the fixture below the prior is
transient and the causal-state count is 3, while 4 beliefs are reachable in
total.

### 1.3 Input-driven chains and distributional context

An **input-driven chain** has interface inputs `a in A`, per-input rational
kernels `P_a`, labels, and initial law. An i.i.d. environment input law `mu_A`
marginalizes to the effective kernel `P(mu_A) = sum_a mu_A(a) P_a`. The
E-restricted response law is the output-label word law under this effective
process. More general stochastic environments (Markov input processes) work by
the same collapse statement; only i.i.d. laws are used in the fixtures.

### 1.4 Allowed replacement classes and cost units

We compare four objects, never conflating them:

1. **Label-respecting Markov abstraction** of a given chain: a partition
   quotient with `m` blocks (state count `m`), either *strong* (one macro
   kernel valid for every initial law) or *weak* (macro kernel for a fixed
   declared initial law).
2. **Finite HMM generator** of a process law: any finite edge-HMM whose
   output law matches (state count `n`, internal entropy `H[hidden state]`).
3. **Causal-state / epsilon-machine** representation: state count = number of
   causal states; `C_mu = H[causal state]`.
4. **Prescient rival**: a random variable `R = f(past)` that is as predictive
   as causal states, `H(Future_L | R) = H(Future_L | S)` for all `L`.

Cost units are state count (`#states`/`#blocks`), persistent bits
`ceil(log2 #states)` where relevant, and entropy in bits `H[state]` or `C_mu`.
Transition/encoder table storage is not included in this lane (Round 4 showed
table accounting can erase persistent-bit gains); statements here are only
about state count and state entropy.

---

## 2. Theorem 1 — Distributional contextual collapse (proved)

**Theorem 1.** Fix finite alphabets, a stochastic context `E` (environment
process/input law plus declared initial law), a finite horizon `T` or the
stationary law, an observation map, and an *intrinsic* class `K` of finite
stochastic transducers/HMMs (membership in `K` does not depend on the source
`R`). Let `P_E(R)` be the exact E-restricted external output law on words of
length at most `T` (or the full stationary process law). If
`P_E(R_1) = P_E(R_2)`, then
`{K in K : K realizes P_E(R_1)} = {K in K : K realizes P_E(R_2)}`, so the
minimum state count, minimum persistent bits and minimum internal entropy over
`K` are equal for `R_1` and `R_2`.

**Proof.** Membership in `K` is intrinsic, and realization of the declared
E-restricted law is a predicate of `K` and `P_E(R)` only. Equal restricted
laws therefore define the same feasible subset of `K`; every minimum over that
subset is equal. QED.

**Scope/failure boundaries (same as Round 4, stochastic form).**
- Quotients of the source presentation (`C_quot`), or replacement classes
  relative to `R`, are not intrinsic and can differ on equal laws (hidden
  states, redundant transitions, unobserved structure).
- Finite-horizon law equality does not imply stationary equality; stationary
  and finite-horizon costs are different units.
- Distributional equality under one input law does not imply equality under
  another law. In particular the *minimizer class* can change with the law
  (Counterexample 3); Theorem 1 concerns a fixed declaration, not law
  independence.
- The theorem is a scope statement, not a new general realization theorem; it
  is the stochastic counterpart of Moore/Nerode/Kalman/Tether collapse noted
  in Round 4. The nontrivial lane content is the comparisons below.

---

## 3. Theorem 2 — Prescient rivals: causal states minimize both `C_mu` and state count (proved)

**Theorem 2 (finite-state shadow of Shalizi–Crutchfield Thms 1–2 and Refinement
Lemma).** Let a stationary process have finite causal-state set `S` with all
causal states of positive probability and pairwise distinct future laws. If a
rival `R = f(past)` is prescient, i.e.
`H(Future_L | R) = H(Future_L | S)` for every future horizon `L`, then almost
surely `R` refines the causal-state partition. Consequently
`#states(R) >= #S` and `C_mu(R) = H[R] >= H[S] = C_mu(S)`, with equality only
when `R` agrees with `S` up to relabeling on positive-probability histories.

**Proof sketch (finite horizon, finite support).** Each rival state `r` has a
conditional future law equal to the mixture
`sum_s P(s | r) P(Future_L | S=s)`. If `r` intersects two causal states `s != s'`
with distinct future laws, then at some horizon `L` the two conditional
distributions `P(Future_L | S=s)` and `P(Future_L | S=s')` differ. Shannon
entropy is strictly concave on the simplex (`x log x` strictly convex), so the
entropy of the nontrivial mixture is strictly larger than the weighted average
of the two component entropies:
`H(Future_L | r) > sum_s P(s | r) H(Future_L | S=s)`.
Averaging over `r` gives `H(Future_L | R) > H(Future_L | S)`, contradicting
presciency. Hence each positive-probability rival state is contained a.e. in
one causal state, i.e. `R` refines `S`; state count and entropy then both
cannot be smaller. QED.

This is exactly the Refinement Lemma (Shalizi–Crutchfield 2001; audited in
Round 3 `sources/round3_sources.md` R3-S11 and lane 4 S39). It shows that
**state-count and entropy minimization do not diverge within the
prescient-rival class**, contrary to the occasional informal reading that
"causal states minimize entropy but not state count". What *does* happen is
that the prescient-rival class is a class of functions of the past; arbitrary
generative HMMs can have fewer hidden states (Counterexample 1).

**Exact finite check on the reset fixture.** For all 4 partitions of the 3
causal states that are not the discrete partition (one 1-block and three
2-block coarsenings), the exact rational conditional next-symbol entropy
strictly increases relative to `H(next symbol | causal state)`:
`H(next | C) = 0.661929011...` bits (rounded) versus coarsened values
`0.662435942...`, `0.662209310...`, `0.662740241...`, and `0.662768204...`
bits; exact comparisons are all `+1` (see
`results.json fixtures.reset_hmm.coarsening_entropy_checks`). Thus every
coarsening fails even one-step presciency.

---

## 4. Counterexample 1 — State-count vs entropy divergence across generative HMMs (proved)

### 4.1 The exact 2-state HMM

Hidden states `S = {0,1}`, alphabet `O = {A,B,C}`. From hidden state 0, emit
`(A,B,C)` with probabilities

```
m0 = (1/20, 9/10, 1/20)
```

and from hidden state 1 with

```
m1 = (1/20, 17/20, 1/10).
```

After emitting a symbol the next hidden state is sampled from the rank-1 reset
posterior

```
A -> (0,1)      (state 1 certainly)
B -> (1/2,1/2)
C -> (1,0)      (state 0 certainly)
```

independently of the current hidden state. Thus the edge kernels are
`K[o][s,s'] = m_s[o] * v_o[s']` with `v_A=(0,1)`, `v_B=(1/2,1/2)`,
`v_C=(1,0)`; rows sum to 1 exactly. The hidden chain transition is

```
P_h = [[1/2, 1/2],
       [21/40, 19/40]]
```

with exact stationary distribution `pi_h = (21/41, 20/41)` (verified by exact
solve and residual check).

### 4.2 Three recurrent causal states

After observing any symbol `o`, the belief over the next hidden state is
exactly `v_o`, independent of the prior. The reachable belief set from
`pi_h` is `{pi_h, v_A, v_B, v_C}` (4 beliefs); `pi_h` is transient because
every symbol moves to one of the three reset beliefs, and the three reset
beliefs are mutually reachable and recurrent. Exact stationary belief weights
masses on `{v_A, v_B, v_C}` are

```
pi* = (1/20, 359/410, 61/820)
```

(also checked by exact stationarity on the belief transition matrix).

The next-symbol distributions from the three recurrent beliefs are

```
p=0   (v_A): (1/20, 17/20, 1/10)
p=1/2 (v_B): (1/20, 7/8,   3/40)
p=1   (v_C): (1/20, 9/10,  1/20)
```

which are pairwise distinct (B-probabilities `17/20`, `7/8`, `9/10`), so the
three beliefs are distinct causal states. The exact future observable span has
dimension 2; no two of the recurrent beliefs are future-law equivalent, while
the transient prior is not equivalent to any recurrent belief. The extracted
3-state unifilar epsilon-machine has transition rows equal to the three rows
above (`fixtures.RESET_EPSILON_Q`), initial masses `pi*`, and generates
the same stationary output process: the disjoint-union observable-span
certificate proves exact equality of word probabilities for **all** finite
words (span dimension 2), and direct exact distributions agree for lengths
1..5 (`results.json`).

### 4.3 Minimum generative state count = 2, causal-state count = 3

- A 2-state HMM generator exists (the fixture).
- A 1-state HMM generator would produce i.i.d. output symbols. This process is
  not i.i.d.: exact length-2 computation gives
  `P(O_0=A, O_1=B) = (1/20)(17/20) = 17/400`, while
  `P(O_0=A)P(O_1=B) = (1/20)(359/410) = 359/8200`, and
  `17/400 != 359/8200`. Therefore no 1-state HMM generates the process, so the
  minimum generative HMM state count is exactly 2.
- Causal-state count is 3.

Hence `min generator state count = 2 < 3 = causal-state count`. The extra
causal state arises because a non-unifilar hidden-state generator's belief can
depend on the past in more ways than the hidden state itself; the epsilon-machine
is minimal among prescient/unifilar predictive presentations, not among all
generative HMMs.

### 4.4 Exact entropy ordering divergence

Exact comparison uses the rational certificate
`2^(D H(p)) = prod_i (1/p_i)^(D p_i)` (see §7). The result is

```
C_mu = H(1/20, 359/410, 61/820)      <  H(21/41, 20/41) = H(hidden state)
        0.662768204... bits (rounded)      0.999570839... bits (rounded)
```

with `entropy_cmp(C_mu_dist, hidden_dist) = -1` (exact). Therefore the two
exact generators of the same stationary process are ordered oppositely:

| generator | state count | persistent bits `ceil(log2 k)` | internal state entropy |
|---|---|---|---|
| 2-hidden-state HMM (state-count-minimal generator) | 2 | 1 | `0.999571...` bits |
| 3-causal-state epsilon-machine | 3 | 2 | `0.662768...` bits (`C_mu`) |

So state-count minimization and internal-state-entropy minimization over exact
generators select different presentations. This does not contradict Theorem 2
(Shalizi–Crutchfield Theorem 2): the 2-state hidden state is not a function of
the past and is not a prescient rival, so its entropy is not lower-bounded by
`C_mu`. We do **not** claim that the 3-state epsilon-machine is globally
entropy-minimal among all HMMs of every size; the proved claim is the
state-count minimum (2), the causal-state count (3), and the exact entropy
ordering of these two exact generators.

---

## 5. Counterexample 2 — Probabilistic bisimulation strictly finer than trace-law equivalence (proved)

### 5.1 The 5-state chain

Labels `L = (0,0,1,1,0)` and exact rational transition rows

```
state 0: (3/4,   0,   1/4,  0,    0)
state 1: (1/4,  1/4,   0,   1/2,  0)
state 2: (1/4,   0,    0,   1/2, 1/4)
state 3: (0,   1/2,   1/4,  1/4,  0)
state 4: (0,    0,    1/2,  1/4, 1/4)
```

- **Probabilistic bisimulation:** the coarsest label-respecting bisimulation is
  discrete `{{0},{1},{2},{3},{4}}` (5 blocks). Partition refinement and an
  independent brute-force check over all 10 label-respecting partitions
  (Bell(3)*Bell(2)) agree; the coarsest feasible partition is unique.
- **Trace-law equivalence:** the exact finite observable span
  `f_empty=1`, `f_{l w} = D_l P f_w` has dimension 3. The three basis vectors
  satisfy `b[2] == b[3]` identically, so states 2 and 3 have identical
  probability for every finite label word (not just a finite prefix). The
  exact trace classes are `[[0],[1],[2,3],[4]]`; all other pairs are
  distinguished by the basis.

### 5.2 Exact 4-state trace merge

Merge states 2 and 3 into one state (new index 2); new state count 4, labels
`(0,0,1,0)`, rows

```
(3/4,   0,   1/4,  0)
(1/4,  1/4,  1/2,  0)
(1/4,   0,   1/2, 1/4)
(0,    0,   3/4, 1/4)
```

with the pushforward of the old uniform initial law `(1/5,1/5,2/5,1/5)`.
The disjoint-union observable-span certificate (span dim 3) proves exact
equality of the label-word law for all finite words from every old state to its
image (states 0,1,4 mapped identically; both 2 and 3 mapped to new 2), and from
the chain initial laws. Finite prefix distributions lengths 1..4 agree too.

The merge block `{2,3}` is **not** strongly lumpable / not a probabilistic
bisimulation (refinement splits 2 and 3 after the other blocks split), so this
4-state exact chain is not a lumping quotient of the 5-state chain. The
coarsest probabilistic bisimulation quotient has 5 blocks, while an exact
trace-law equivalent generative chain has 4 states. We do not claim 4 is
minimal over all possible 2- or 3-state HMMs; the proved separation is
`4 < 5` between a trace-exact generative replacement and the bisimulation
quotient.

---

## 6. Theorem 3 / Counterexample 3 — Exact vs uniform causal abstraction = weak vs strong lumpability; distributional context changes minimizers

### 6.1 Terminology and correspondence

Beckers–Halpern (2019, Defs. 3.1, 3.5, 3.7, Prop. 3.6, Thm. 3.8; Round 3
source ledger R3-S12) define an **exact (tau,omega)-transformation** relative
to a fixed probability law on contexts, and a **uniform** transformation as one
requiring exactness for every context law (equivalently a compatible context
map `tau_U`). They define no state-count minimization. We instantiate this
distinction for finite labelled Markov chains with contexts = initial laws (and,
in the input-driven case, environment input laws), macro model = a Markov
chain on partition blocks with kernel `Q`, and let `tau` be a surjective
label-respecting partition map.

**Theorem 3.** Let `Lambda` be a label-respecting partition of a finite
labelled Markov chain `(S,P,L,pi)`.
1. The following are equivalent:
   (a) `Lambda` admits a **uniform causal abstraction**: there is a single
       stochastic kernel `Q` on blocks such that for every initial law `pi'`
       the pushed-forward block process `Lambda(X_0), Lambda(X_1), ...` is
       Markov with kernel `Q` and initial law `Lambda_* pi'`;
   (b) `Lambda` is **strongly lumpable** (Kemeny–Snell): for every block `B`
       and target block `B'`, `sum_{t in B'} P(s,t)` is the same for all
       `s in B`;
   (c) the block relation is a **probabilistic bisimulation** (Larsen–Skou) on
       the label-respecting partition.
2. `Lambda` admits an **exact causal abstraction for a fixed initial law `pi`**
   (some stochastic `Q_pi` such that the block process is Markov with `Q_pi`
   under `pi`) iff `Lambda` is **weakly lumpable** under `pi`.
3. Moreover, weak lumpability under `pi` is decidable exactly by the finite
   span criterion: let `u_h = pi D_{b_0} P D_{b_1} ... P D_{b_t}` range over
   unnormalized state distributions after reachable block histories ending in
   block `b_t`; let `W_b` be the rational span of all such vectors supported on
   block `b`. Then `Lambda` is weakly lumpable under `pi` iff for every block
   `b` there exists a probability row `Q(b,.)` with
   `sum_s u[s] P(s,B') = Q(b,B') sum_s u[s]` for every `u in W_b` (checked on a
   basis of `W_b`).

**Proof.**
(1) (a) ⇒ (b): take point-mass initial law `pi' = delta_s` for each
` s in B`. The one-step block law from `B` must equal row `Q(B,.)`, giving
`Q(B,B') = sum_{t in B'} P(s,t)` independent of `s in B`. Conversely, under
(b) the choice `Q(B,B') = sum_{t in B'} P(s,t)` is well-defined and induction
on `t` factorizes the block-trajectory law for every initial law. The
bisimulation equivalence is exactly the same block-sum constancy (with
labels); coarsest label-respecting strong lumping is obtained by partition
refinement.
(2) and (3): the block process is Markov with `Q` under `pi` iff for every
reachable block history `h` ending in block `b`, the conditional next-block
probability `(u_h P D_{B'} 1)/(u_h 1)` equals `Q(b,B')`. These are linear
identities in `u_h`, so holding for all reachable histories is equivalent to
holding on a linear basis of the reachable span `W_b`. The closure under
`u -> u P D_{B'}` computes `W_b` exactly in finite dimension. QED.

The implementation (`markov.weak_lumpability`) realizes this span closure and
exact solution; `checker.history_markov_check` independently enumerates
positive-probability block histories up to bounded length for corroboration.
`uniform_causal_abstraction` / `exact_causal_abstraction` wrap strong/weak
checks. A bounded exhaustive scan over all 216 three-state chains with entries
in `{0,1/2,1}` and all binary label patterns and all label-respecting
partitions (2592 partition checks) found 0 refinement-vs-brute bisimulation
mismatches, 0 strong-lumping-vs-uniform-trajectory mismatches, and 0 cases
where the span decision said weak while the bounded history check failed; every
non-weak partition got a bounded exact history witness.

### 6.2 The 3-state controlled chain

Interface inputs `a in {0,1}`, states `{0,1,2}`, observable labels
`L=(A,A,C)`, exact kernels

```
P0:                           P1:
[1/4, 1/4, 1/2]               [1/2, 1/2, 0  ]
[1/2, 1/2, 0  ]               [1/4, 1/4, 1/2]
[1/2, 1/2, 0  ]               [1/2, 1/2, 0  ]
```

and i.i.d. environment input law `P(input=1)=p`; the effective kernel is
`P(p) = (1-p)P0 + p P1`. All `P(p)` have the same exact stationary distribution
`(2/5,2/5,1/5)`. The declared partition is `Lambda = {(0,1),(2)}` (labels `A`
and `C`).

**Case p = 1/2 (balanced input law).**
`P(1/2)` has rows 0 and 1 both `(3/8,3/8,1/4)`. Thus `Lambda` is strongly
lumpable, with quotient kernel

```
Q = [[3/4, 1/4],
     [1,   0  ]]
```

and macro labels `(A,C)`. The coarsest label-respecting strong lumping and
coarsest probabilistic bisimulation both have 2 blocks `{(0,1),(2)}`; the
minimum strong (uniform) quotient has 2 blocks. Weak/exact abstractions hold
for every initial law with the same `Q`, and block trajectories match the macro
chain for horizons 0..3.

**Case p = 0 (input 0 always).**
`P(0)` has exit-to-C probabilities `1/2` from state 0 and `0` from state 1, so
`Lambda` is **not** strongly lumpable; the coarsest strong/bisimulation
quotient is discrete 3 blocks. The minimum uniform/strong abstraction has 3
blocks, independent of initial law.

Yet for the initial law `pi_sym = (1/2,1/2,0)` (also for `pi_uniform =
(1/3,1/3,1/3)` and `pi_stationary = (2/5,2/5,1/5)`), `Lambda` **is weakly
lumpable** with the same kernel `Q = [[3/4,1/4],[1,0]]`. The span dimensions
are `(1,1)` and the conditional next-block probabilities from every reachable
history are constant: within block `{0,1}` the conditional state distribution
stays uniform (uniform on `{0,1}` is a left eigenvector of the within-block
submatrix, and entry from state 2 is uniform), giving exit probability
`(1/2)(1/2)+(1/2)(0)=1/4`. Exact block-trajectory distributions match the
2-state macro chain for horizons 0..3, and the bounded history check passes.
So the exact/weak minimizer at `p=0, pi_sym` is **2 blocks**, strictly smaller
than the uniform/strong minimum of 3 blocks.

For the initial law `pi_delta0 = (1,0,0)` at `p=0`, `Lambda` is **not weakly
lumpable**: the exact bounded history check finds histories `[0]` and `[0,0]`
with conditional next-block rows `[1/2, 1/2]` and `[3/4, 1/4]` respectively.
The minimum label-respecting weak quotient is then 3 blocks (discrete).

**Case p = 1.** Mirrors `p = 0` with states 0 and 1 swapped: not strongly
lumpable; weak 2-block quotient for `pi_sym`/`pi_uniform`/`pi_stationary`, failure
for `pi_delta0` (witness rows `[1,0]` vs `[3/4,1/4]`); minimum weak blocks 3
for `pi_delta0`.

### 6.3 Consequences for distributional context

The same chain gives two independent law-dependence phenomena:

1. **Environment input law changes the uniform/strict minimizer.** The
   coarsest strong lumping / probabilistic-bisimulation block count is 2 at
   `p=1/2` and 3 at `p=0` and `p=1`. The cancellation at `p=1/2` is a mixture
   effect; if the input symbol were observed externally, the cancellation would
   not occur and the analysis would be per-input. The distributional context
   here marginalizes an unobserved input.
2. **Initial-law context changes the exact/lumpable minimizer at fixed
   dynamics.** At `p=0` (and `p=1`), the minimum weak-lumping block count is 2
   for `pi_sym`, `pi_uniform`, `pi_stationary`, and 3 for `pi_delta0`. The
   uniform/strong minimizer is law-independent (3 at `p=0`, 2 at `p=1/2`).

Thus exact (law-specific) minimizers can be strictly coarser than uniform
minimizers, and change with the distributional context; strong lumping /
probabilistic bisimulation is strictly finer and law-independent. This is the
precise Markov-chain shadow of the exact/uniform causal-abstraction
distinction.

---

## 7. Exact arithmetic, decisions, and verification

### 7.1 Exact entropy comparison

For rational distributions `p, q`, let `D` be the lcm of all denominators of
entries of both. With `p_i = a_i / D`,

```
2^(D * H(p)) = prod_i (1/p_i)^(D p_i) = prod_i (D/a_i)^(a_i) in Q.
```

Since `x -> 2^(Dx)` is strictly increasing, comparing these exact rationals
decides `H(p) vs H(q)` with no transcendental approximation. For
rational-weighted sums `sum_k w_k H(dist_k)` (conditional entropies), the same
construction clears denominators of `D w_k p_{k,i}` and yields an exact
rational. `entropy_cmp` and `entropy_sum_cmp` implement these; all reported
entropy inequalities are exact. Display floats (`entropy_bits_rounded`,
`entropy_sum_bits_rounded`) use `math.log2` and are labeled rounded.

### 7.2 All-horizon process-equality certificate

For HMMs, word probabilities are `b K[o_0]...K[o_{L-1}] 1`. The finite
observable span obtained by closing `{1}` under `v -> K[o] v` spans all
`f_w = K[o_0]...K[o_{L-1}] 1`. For two HMMs/initial laws, build the disjoint
union block-diagonal kernels and `delta = (mu_1, -mu_2)`; equality of word
probabilities for all finite words holds iff `delta` is orthogonal to the whole
basis. This is an exact finite certificate (span dimension at most `n_1+n_2`),
not a finite-prefix test. The same construction with `D_l P` gives the labelled
Markov chain trace observable span.

### 7.3 Independent checks and exhaustive scan

- `checker.brute_force_bisimulation_partitions` enumerates all label-respecting
  partitions and tests the probabilistic-bisimulation relation directly; agrees
  with partition refinement on all fixture chains and scan chains.
- `checker.history_markov_check` enumerates positive-probability block histories
  up to a bounded length using exact fractions; gives finite witnesses when
  weak lumpability fails and corroborates passing cases.
- `checker.exhaustive_small_scan(2)`: 216 chains, 2592 partition checks;
  0 mismatches in all exact identities and 0 non-weak partitions without a
  bounded witness.
- `markov.minimizers` enumerates all label-respecting partitions (restricted to
  states reachable from the declared initial law) and reports all minimizing
  weak/strong partitions.

---

## 8. Prior-art boundary and novelty

- **Causal states / `C_mu` minimize entropy among prescient rivals, not state
  count over all generators.** Shalizi–Crutchfield (2001) Definitions 4–5,
  11–12, Theorems 1–4, and the Refinement Lemma (audited Round 3 R3-S11; lane
  4 S39). Our Counterexample 1 is consistent with those theorems and shows the
  finite-generator vs prescient-rival distinction explicitly; it is not a
  counterexample to Shalizi–Crutchfield.
- **Strong/weak lumpability and probabilistic bisimulation** are classical:
  Kemeny–Snell Ch. 6 §6.3 (strong lumpability; weak lumpability with declared
  initial law), Larsen–Skou (1991) probabilistic bisimulation (Round 3
  R3-S25). The exact span criterion for weak lumpability is a linear-algebra
  restatement of the history condition; the bounded scan is a finite check.
- **Exact/uniform causal abstraction** is Beckers–Halpern (2019) Defs. 3.1,
  3.5, 3.7, Prop. 3.6, Thm. 3.8 (Round 3 R3-S12); they define no state-count
  cost. Our Theorem 3 is a Markov-chain specialization (initial-law contexts,
  Markov kernels), not a claim about general recursive causal models.
- **Trace-law equivalence vs bisimulation** is standard in probabilistic
  process theory (bisimulation strictly finer than trace distributions);
  our 5-state rational witness with an all-horizon observable-span certificate
  is a small exact instance.
- **Classical realization collapse** (Moore/Nerode, Kalman, Tether) underlies
  Theorem 1; Round 4 established the deterministic scope theorem and quotient
  boundaries. This lane does not claim a new general realization theorem.
- **Plausibly lane-local contribution:** explicit exact rational counterexamples
  with certified arithmetic for (i) state-count vs internal-entropy ordering
  across an exact 2-state generator and 3-state epsilon-machine, (ii) 4-state
  trace-exact merge vs 5-block probabilistic bisimulation, (iii)
  distributional-context/initial-law minimizer changes with exact weak/strong
  lumpability, plus the exact comparator and span algorithms. Novelty is
  narrow and witness-based; lane 10 source audit should verify no closer
  prior exact examples.

---

## 9. Open risks / limitations

1. **Global entropy minimization over all HMM generators is not proved.**
   Counterexample 1 proves state-count minimum = 2 and causal-state count = 3,
   and proves the entropy ordering of those two exact generators; it does not
   rule out some other HMM with more states and lower hidden entropy than
   `C_mu`. Such a model would not be a prescient rival (its hidden state is not
   a function of the past), so this is an open optimization question, not a
   contradiction.
2. **Trace-exact merge minimality is not proved.** The 4-state merged chain in
   Counterexample 2 is exact for all finite words and smaller than the
   5-block bisimulation quotient, but no lower bound rules out a 2- or 3-state
   trace-exact generative model from the chosen initial law. The token claim is
   the strict 4 < 5 separation against probabilistic bisimulation.
3. **Weak lumpability implementation assumes all states reachable from the
   declared initial law.** `markov.weak_lumpability` raises if a state is not
   reachable; minimizer enumeration first restricts to reachable states, which
   is the appropriate distributional-context quotient convention. Statements
   about unreachable states or about uncharged encoder/interface tables are not
   made here.
4. **Stationary vs finite-horizon.** Causal-state counts and `C_mu` in
   Counterexample 1 are for the stationary process. Starting from time 0 with
   the prior `pi_h` adds a transient empty-history belief (4 reachable beliefs
   total), so finite-horizon layered counts can differ; this mirrors Round-4
   layered/stationary distinctions and is stated explicitly in
   `reachable_belief_count` vs `recurrent_belief_count`.
5. **Distributional equality is law-dependent.** The controlled-chain
   cancellation at `p=1/2` relies on the unobserved input being marginalized.
   If the environment input is externally observed, strong lumpability must
   hold per input and the `p=1/2` collapse disappears; this is a declared
   observation-map choice, not a universal claim.
6. **Causal abstraction mapping is a specialization.** Theorem 3 covers
   initial-law contexts and Markov kernels for finite labelled chains; it does
   not inherit Beckers–Halpern results for arbitrary deterministic causal
   models with interventions/contexts.
7. **Bounded exhaustive scan scope.** The scan covers `n=3`, entries multiples
   of `1/2`, binary labels with both labels present. It gives 0 mismatches on
   those 216 chains and 2592 partitions; no asymptotic or all-`n` claim is
   made.
8. **Source novelty.** Prior-art audit in this lane is inherited from Round-3
   and Round-4 source ledgers; fresh bibliographic confirmation is left to
   Round-5B lane 10.
