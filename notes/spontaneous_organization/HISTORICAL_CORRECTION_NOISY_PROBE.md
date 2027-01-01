# Historical Correction — Noisy-Probe Infinite-Horizon Zero-Error Claim

**Erratum ID:** `ERR-SO-NOISYPROBE-01` (local to this record).
**Status:** Additive errata/counterexample record for the Spontaneous Organization
program. No frozen Necessary Fabric file is edited; every prior path below was
read only and remains byte-identical.
**Governing direction:** `DIRECTION.md` (sustained, generative organization;
operational distinctions between observable behaviour, causal realization and
representation). Program brief `SPONTANEOUS_ORGANIZATION_PROGRAM.md`, section
"Mathematical and historical discipline", requires this explicit correction and
connection to current observer/measurement theory. Orientation:
`notes/spontaneous_organization/orientation.md` item 2.

## 1. Prior claims located (read-only)

The erroneous sentence is in the Stage-5 source field and its generated copies:

| File | Line | Content |
|---|---:|---|
| `experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/infinite_horizon_pomdp.py` | 53 | `"p_lt_half": "binomial failure P[flips >= (n+1)/2] -> 0 as odd n -> infinity, so majority-probe success -> 1; a sequential confidence-threshold stopping policy attains almost-sure correct classification for p<1/2."` |
| `experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/data/raw.json` | 13 | identical field |
| `experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/data/results.json` | 17 | identical field |
| `notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/visualizations/metadata.json` | 108 | identical field |

The false clause is **"a sequential confidence-threshold stopping policy attains
almost-sure correct classification"**. It conflates a sequence of finite-horizon
success probabilities tending to 1 with the existence of a single
almost-surely terminating policy whose error is zero.

Related prior statements are mathematically correct when "value 1" is read as a
supremum/limit and are not retracted, only explicitly qualified:

- `notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/claims.tsv:3`
  (`NB5-02`) says "supremum success 1" for p<1/2 or p>1/2 and "exactly 1/2" at
  p=1/2. The supremum claim is correct; the words "infinite-horizon noisy-probe
  values" must not be read as attainment.
- `notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/dispositions.md:17-20`
  (T4) says "infinite-horizon values: p<1/2 or p>1/2 ->1". Interpret as
  limit of finite-horizon values / supremum, not an attained zero-error policy.
- `notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/discoveries.md:7-8`,
  `report.md:12-14`, `ASSUMPTIONS.md:3-6` and
  `manuscript_necessary_fabric.md:385-386` correctly say "supremum" or "tend
  to/tending to 1"; they require the same non-attainment qualifier.

## 2. Corrected theorem, proof, and counterexample

### 2.1 Setup and hypotheses

Consider the Stage-4/5 noisy-probe model with flip probability
`0 < p < 1` (the reported informative case is `p = 1/4`), two simple
hypotheses `H0`, `H1` with common prior `1/2` (the prior does not affect the
impossibility), and a finite binary observation alphabet. Under `H0` the
observations are i.i.d. `Bernoulli(p)` and under `H1` i.i.d.
`Bernoulli(1-p)` (up to the role label). Let `Y_1,Y_2,...` be the observation
sequence and `P_i` the law under `H_i`, with `P_i^n(w) > 0` for every `n` and
every `w in {0,1}^n`. Equivalently, **every
finite observation sequence has positive probability under both hypotheses**.
This holds for `0 < p < 1` because both channel outcomes have positive
probability; it fails at `p = 0` (or `p = 1`), where finite supports separate.

Let `F_n = sigma(Y_1,...,Y_n)`, let `tau` be a stopping time adapted to
`(F_n)`, and let `delta` be an `F_tau`-measurable decision in `{0,1}`,
computed only at `tau < infinity`. A "policy" is a pair `(tau, delta)`.

A policy is **almost-surely terminating** when `P_i(tau < infinity) = 1` for
both `i = 0,1` (or at least for every hypothesis under which correctness is
claimed). Its errors are
`alpha = P_0(delta = 1)` and `beta = P_1(delta = 0)`.

### 2.2 Exact non-attainment theorem

**Theorem (zero error is not attained).** Under the positive-finite-cylinder
hypothesis above, there is no stopping rule `(tau, delta)` with
`P_0(tau < infinity) = P_1(tau < infinity) = 1` and `alpha = beta = 0`.
Moreover:

1. If `P_0(tau < infinity) = P_1(tau < infinity) = 1` and `alpha = 0`, then
   `beta = 1`. Likewise `beta = 0` implies `alpha = 1`.
2. If `P_0(tau < infinity) = P_1(tau < infinity) = 1` and both hypotheses are
   classified correctly with positive probability (`alpha < 1` and
   `beta < 1`), then `alpha > 0` and `beta > 0`. Hence any nondegenerate
   almost-surely terminating test has strictly positive error under both
   hypotheses.
3. For `p != 1/2` there is no uniform positive lower bound over all policies:
   for every `epsilon > 0`, a fixed finite-horizon majority test uses some
   finite `n`, terminates almost surely (indeed deterministically at `n`), and
   has `alpha + beta` / equal-prior error at most `epsilon`. Thus for
   `0 < p < 1`, `sup_policy P(correct) = 1` when `p != 1/2`, and `1/2` when
   `p = 1/2`, but for `0 < p < 1` the supremum is **not attained** (at the
   degenerate endpoints `p = 0` or `p = 1` finite perfect separation is
   possible).

**Proof.** For each `n`, define
`A_{i,n} = {tau = n, delta = 1} in F_n`. Since `F_n` is finite and generated by
the atoms `[w] = {Y_1...Y_n = w}`, each `A_{i,n}` is a finite union of such
atoms. Suppose `alpha = P_0(delta = 1) = 0`. Then
`0 = alpha = sum_n P_0(A_{0,n})`. Each term is nonnegative, so
`P_0(A_{0,n}) = 0` for every `n`. Because every atom `[w]` has `P_0([w]) > 0`,
the only union of atoms with `P_0`-measure zero is the empty set; hence
`A_{0,n} = emptyset` for all `n`. Therefore `{delta = 1, tau < infinity}` is
empty, and

`beta = P_1(delta = 0) = P_1(tau < infinity) = 1`.

The reverse implication is symmetric. This proves (1) and the main claim. For
(2), if `alpha < 1` then `P_0(tau < infinity, delta = 0) > 0`, so some finite
stopping history decides 0; that finite cylinder has positive `P_1`-probability
and is therefore part of the `P_1`-error, giving `beta > 0`. Symmetrically
`beta < 1` gives `alpha > 0`. Part (3) follows from the binomial majority
calculation in section 3: the finite-horizon error tends to 0 but is positive
at every finite `n`. ∎

**Randomized policies.** Allowing private randomization independent of the
observations does not help. Condition on the random seed `r`: by Fubini, if
the randomized policy had zero error and a.s. termination under both
hypotheses, then for almost every `r` the deterministic policy `(tau_r,
delta_r)` would have zero error and a.s. termination under both, contradicting
the theorem.

**Continuous observations (clarification).** The same proof needs only
finite-stage mutual absolute continuity, `P_0|_{F_n} ~ P_1|_{F_n}` for every
`n`: zero `P_0`-measure of each `A_{0,n}` then forces zero `P_1`-measure. Full
positivity of every finite cylinder is the discrete specialization used here.

### 2.3 Why the prior "confidence-threshold" sentence is false; counterexamples

The original sentence asserts that some sequential confidence-threshold policy
"attains almost-sure correct classification". By the theorem, no such policy
exists in this full-support model. Explicitly:

- **Finite confidence threshold.** Stop as soon as the posterior probability of
  one hypothesis is at least `1 - epsilon` with `0 < epsilon < 1/2` (for
  example `3/4`). With `p = 1/4`, the log-likelihood ratio is a random walk
  with nonzero drift and finite threshold, so the stopping time is finite
  almost surely under both hypotheses; nevertheless its error is strictly
  positive by Theorem (1). At threshold `3/4`, stopping after the first probe
  already attains the threshold and has error `1/4`.
- **Threshold pushed to certainty (`1`).** At every finite `n` both hypotheses
  assign positive probability to every length-`n` word, so the posterior is
  never exactly 0 or 1. A rule that stops only at certainty therefore never
  stops at any finite time and is not almost-surely terminating.
- **Growing threshold.** If the threshold grows with `n` while the rule still
  stops almost surely under both hypotheses, the same theorem applies: its
  error is positive (and the rule may fail to stop if the threshold grows too
  fast). Letting the threshold tend to 1 as `n` grows can make the error tend
  to 0, which is exactly convergence of values, not zero error at one policy.
- **Fixed-horizon majority as a counterexample to attainment.** For any odd
  `n`, majority vote over `n` probes terminates at `n` (a.s.) and has strictly
  positive error `sum_{k >= (n+1)/2} C(n,k) p^k (1-p)^{n-k}`. It approaches 0
  as `n -> infinity`, but no finite `n` gives 0.

A useful sharp boundary is the support condition. If some finite cylinder has
probability zero under one hypothesis and positive probability under the other,
a finite test can separate; Polyanskiy–Wu's sequential example (§16.3, p.267)
waits for the first appearance of an atom exclusive to one hypothesis and
achieves zero error with finite mean. For `p = 0` in the Stage-4 model, the
deterministic probe has disjoint supports and zero error at horizon 2. For
`p = 1/2`, the two hypotheses put the identical distribution on observations,
so no policy can exceed prior success `1/2`. Positive probability under both
hypotheses on every finite word is exactly what rules out finite-time perfect
separation here.

### 2.4 Infinite-tail singularity is not finite-time attainment

For the noisy-probe channel (`H0: Y_t` i.i.d. `Bernoulli(1/4)`; `H1: Y_t`
i.i.d. `Bernoulli(3/4)`), the full product measures on `{0,1}^N` are mutually
singular by the strong law of large numbers (and Kakutani's dichotomy): the
limiting frequency of observed 1s is `1/4` under `H0` and `3/4` under `H1`, so
a tail event separates them. This means an ideal observer **who can inspect the entire infinite
sequence** could classify perfectly. But the separating event is a tail event
outside `F_n` for every finite `n`; it is not a finite-time decision event. The
theorem above concerns policies that stop at an almost-surely finite time, and
they cannot exploit this tail separation. This is the precise sense in which
"arbitrarily reliable classification" (`sup = 1`, limiting frequency
identification) does not imply "attainment of zero error by an a.s.-terminating
policy".

## 3. What the observed finite-horizon values mean (read-only)

The Stage-4 exact rational belief DP in
`experiments/necessary_fabric/stage1/stage2/stage3/stage4/stochastic_pomdp.py`
is finite-horizon and is unaffected by the errata. Its reported values for
`H = 0..4` are:

| probe flip `p` | H0 | H1 | H2 | H3 | H4 |
|---|---:|---:|---:|---:|---:|
| deterministic `0` | 1/2 | 1/2 | 1 | 1 | 1 |
| noisy `1/4` | 1/2 | 1/2 | 3/4 | 3/4 | 27/32 |
| noisy `1/2` | 1/2 | 1/2 | 1/2 | 1/2 | 1/2 |

Reading: at `H=0` or `H=1` there is not enough time to probe and repair, so
success is the prior `1/2`. At `H=2`, one probe plus repair gives `1-p = 3/4`
for `p=1/4`; at `H=3`, two probes with Bayesian tie handling give
`(1-p)^2 + p(1-p) = 1-p = 3/4`; at `H=4`, three-probe majority gives
`1 - [C(3,2)p^2(1-p) + p^3] = 27/32`. For `p=0`, one deterministic probe
identifies the class and reachable success is `1` from `H=2`; for `p=1/2`,
observations are independent fair bits and every horizon is `1/2`.
Pre-damage memory gives value `1` because it supplies a perfect pre-damage
observation (a finite separating signal), not because noisy probes attain zero
error.

The Stage-5 majority values at `p=1/4` (`infinite_horizon_pomdp.py:8-18,30-40`,
verified by `verifier.py:14-19` exact binomial recomputation) are:

| odd probes `n` | success | failure |
|---:|---:|---:|
| 1 | 3/4 | 1/4 |
| 3 | 27/32 | 5/32 |
| 5 | 459/512 | 53/512 |
| 7 | 3807/4096 | 289/4096 |
| 9 | 124659/131072 | 6413/131072 |
| 11 | 1012581/1048576 | 35995/1048576 |
| 15 | 131895783/134217728 | 2321945/134217728 |

Each row is the exact success probability of a **finite-horizon** majority
test; failure is strictly positive at every finite `n` and decreases to 0
(Chernoff/binomial tail), so the limit of these finite-horizon values is `1`
and the supremum over policies is `1`. This is what the prior phrase "success
-> 1" supports; it does not support existence of a single a.s.-terminating
zero-error policy. The recorded infinite-horizon supremum dictionary
`{p1_4: 1, p1_2: 1/2, p3_4: 1, p0: 1}` remains correct when read as a supremum
(or limit of finite-horizon values), not as an attained value.

No frozen file was executed or modified for this note; these are read-only
checks of the recorded exact values and their generating formulas.

## 4. Errata and forward consequences

1. **Erratum text for the false field.** If a future living-doc addendum updates
   the generated Stage-5 language, the sentence at `infinite_horizon_pomdp.py:53`
   (and its copies) should read: "binomial failure ->0, so majority-probe
   success ->1 and the supremum over finite-horizon strategies is 1 for
   p<1/2; however, because both hypotheses assign positive probability to
   every finite observation sequence, no almost-surely terminating policy
   attains zero error: every such policy has strictly positive error (indeed if
   one error is zero the other is 1). For every epsilon>0 a fixed finite-n
   majority test has error at most epsilon; the supremum is not attained."
   The frozen files themselves must remain untouched; this record is the
   errata pointer.
2. **`NB5-02` remains valid as a supremum theorem**, with the explicit caveat
   "not attained by any a.s.-terminating zero-error policy; only convergence of
   finite-horizon values". `NB5-01` (finite majority values tending to 1) and
   the finite-horizon `NB4-01` values remain correct as finite computations.
3. **Observer/measurement theory in the current program.** In Lane F/G and the
   shared protocol, four notions must be kept separate:
   - arbitrarily reliable finite-time classification (`sup_policy success = 1`);
   - almost-sure termination of a policy (`P(tau < infinity) = 1`);
   - zero error / almost-sure correctness (`P(delta = correctness) = 1`);
   - identification from an infinite tail event (ideal non-terminating observer,
     singularity of full path measures).
   The noisy-probe model separates all four: `sup=1`, a.s.-terminating policies
   exist with positive error, no a.s.-terminating zero-error policy exists, and
   the full product measures are singular only through a tail event. Any
   current claim that an observer or self-maintaining system "eventually
   identifies" a structure from noisy finite traces must state which of these
   it claims.
4. **Operational consequence for spontaneous organization.** A finite-time
   observer/agent that must act after a noisy observation history with positive
   probability on every finite word cannot certify a hypothesis with zero
   error at a.s.-finite cost; it can only achieve error `epsilon` with horizon
   or confidence cost growing as `epsilon -> 0`. A zero-error finite-time
   observer requires a finite separating event (disjoint support on some finite
   observation, or supplied pre-damage/perfect information as in the Stage-4
   pre-memory comparison). This constrains claims about detecting,
   maintaining, repairing or reproducing organization from noisy probes and
   about "identification in the limit" when the observer must terminate.
5. **Statistical/asymptotic theory and Lean.** Do not encode
   `forall epsilon > 0, exists policy` as `exists policy, error = 0`; formal
   statements must quantify termination and decision at `F_tau` explicitly.
   The global protocol already requires separate attainment / positive-probability
   / almost-sure / fair-schedule labels (`notes/spontaneous_organization/protocol.md:145-150`);
   this erratum is the concrete witness for why that separation is necessary.

## 5. External literature and primary-source evidence

- **Polyanskiy, Y. and Wu, Y., *Information Theory: From Coding to Learning*,
  Cambridge University Press (2022 draft; 2025 edition).**
  URL: https://people.lids.mit.edu/yp/homepage/data/itbook-2022.pdf.
  - Theorem 7.7(a), printed p.95, eq. (7.17):
    `min_phi { P[phi(X)=1] + Q[phi(X)=0] } = 1 - TV(P,Q)`.
    Hence both errors zero requires `TV(P,Q)=1`, i.e. mutual singularity
    (`P perp Q`); absolute continuity/full support rules it out.
  - Remark 7.8, printed p.98: Kakutani's dichotomy for infinite products
    (`sum H^2(P_i,Q_i) = infinity` implies singular; finite sum implies
    equivalent).
  - Section 16.3, printed p.267: "Since `P not perp Q`, we also have
    `P^n not perp Q^n`. Consequently, no finite-sample-size test can achieve
    zero error under both hypotheses"; followed by the disjoint-atom example
    where waiting for the first exclusive atom gives zero error with finite mean.
    Theorem 16.4, pp.267-268, defines `SPRT(A,B)` with stopping time
    `tau = inf{n : S_n >= B or S_n <= -A}` and error bounds `pi_{1|0} <= e^{-A}`,
    `pi_{0|1} <= e^{-B}` for finite `A,B` (positive, not zero).
- **Kakutani, S., "On equivalence of infinite product measures", *Annals of
  Mathematics* 49(1) (1948), 214-224, DOI 10.2307/1969123
  (https://www.jstor.org/stable/1969123).**
  Criterion and theorem numbering as stated in A. Tserunyan, *A modern
  exposition of Kakutani's criterion for equivalence of product measures*
  (2023), https://www.math.mcgill.ca/atserunyan/Research_notes/Undergrad.2023S%20-%20Kakutani%20measure%20equivalence.pdf:
  Theorem 2.3, p.3 (equivalence iff `prod_n rho(mu_n,nu_n) > 0`, equivalent to
  `sum_n -log rho < infinity`) and Corollary 2.10, p.9 (dichotomy: equivalent
  or orthogonal). For constant distinct Bernoulli factors `rho < 1`, so the
  infinite product is orthogonal, while every finite cylinder remains positive
  under both factors.
- **Wald, A., "Sequential tests of statistical hypotheses", *Annals of
  Mathematical Statistics* 16(2) (1945), 117-186, DOI
  10.1214/aoms/1177731118; and *Sequential Analysis*, Wiley (1947), Chapter III.**
  The *Encyclopedia of Mathematics* entry "Sequential probability ratio test"
  (https://encyclopediaofmath.org/wiki/Sequential_probability_ratio_test),
  eqs. (a1)-(a3), records the SPRT with finite boundaries `A < B`, states that
  the stopping number is finite with probability one, and gives the error
  relations `alpha = P_0(lambda_N >= B)`, `beta = P_1(lambda_N <= A)` and
  `beta <= A(1-alpha)`, `1-beta >= B alpha`. In the full-support case our
  theorem strengthens this: finite boundaries leave both errors strictly
  positive (whenever both hypotheses can be correctly decided), and no finite
  boundary choice attains zero error.
- **Filtered-space context (optional, recent preprint):** M. G. Mayer,
  "A characterization of mutual absolute continuity of probability measures on
  a filtered space", arXiv:2411.18555 (2024), Theorem 5.1, p.8, characterizes
  when `P|_{F_n} ~ P'|_{F_n}` for all `n` upgrades to full mutual absolute
  continuity via a martingale tail limit `M`. In our noisy-probe model every
  finite stage is equivalent but the full product may be orthogonal (Kakutani),
  illustrating why finite-stage positivity does not yield a finite-time
  separating event.

## 6. Preservation note

All `experiments/necessary_fabric/...` and `notes/necessary_fabric/...` paths
cited above were inspected read-only and were not edited. This file
(`notes/spontaneous_organization/HISTORICAL_CORRECTION_NOISY_PROBE.md`) is the
sole artifact of this erratum task.
