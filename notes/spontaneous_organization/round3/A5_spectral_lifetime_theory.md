# A5 — Spectral/substochastic Markov and QSD theory for self-maintenance extinction

*Round 3 fresh approach A5. Governing vision: [`DIRECTION.md`](../../../DIRECTION.md);
orientation and scope: `AGENTS.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/{orientation.md,OPERATOR_DIRECTIVE.md}`,
`notes/spontaneous_organization/round3/orientation.md`. No physical, quantum,
gravitational, curvature, dimension, agency or evolutionary-selection claim is
made. No audit loop was run.*

*Workspace:
`experiments/spontaneous_organization/round3/a_extinction_scaling/a5_spectral/`.
The parent `a_extinction_scaling/` workspace is shared with concurrent workers
(A6 and `qsd/`); only the `a5_spectral/` subdirectory and this note were written
by A5.*

## Report (≤200 words)

Round 3 approach A5 develops exact finite-state spectral/substochastic theory
for self-maintenance extinction. For the transient block `Q` of a finite
local-event world, exact identities cover survival `S_n(mu)=mu Q^n 1`,
flux, moments, and the rational survival generating function; exact rational
Collatz–Wielandt, row-defect and m-step bounds bracket `rho(Q)` and mean
lifetimes. A QSD `nu` satisfies `nu Q=rho nu`, giving `S_n(nu)=rho^n`, mean
`1/(1-rho)` and expected visits `nu/(1-rho)`; the Doob h-transform gives the
law conditioned on indefinite persistence. Jordan decomposition yields exact
tail shapes: pure `rho^n` for primitive `Q`; residue-class oscillation for
periodic `Q`; polynomial prefactor `n^{g-1}rho^n` and mean multiplier `g`
for reducible Jordan chains. Exact rational models separate spectral radius
from lifetime: QSD mean `2^N` with entry mean `2`; nilpotent `rho=0` with
mean `m`; Jordan `rho=1/2` with mean `2m`; periodic unique QSD with no
Yaglom limit from a non-QSD start; reducibility-breaking perturbation; and the `rho=1`
positive-survival boundary. For the 12-state Lane–C `n=2, complete, L=2`
register world the exact seed mean is `136/43`, and a rational Collatz
certificate brackets `rho` and QSD mean; the seed mean lies below the QSD
mean. No physical claims.

## 0. Orientation record (`AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can an
   organization maintain the causal fabric necessary for its continued
   existence? A5 isolates the spectral/substochastic slice: what does the
   event-step transient kernel imply exactly about persistence, extinction
   tails, quasi-stationary organization, and lifetime scaling?
2. **Alternatives, competing formulations, assumptions.** Apparent
   self-maintenance can be a QSD-conditioned snapshot, a high survival
   probability from one initial state, a finite-`n` exponentially small
   spectral gap (metastability), a reducible Jordan-chain artifact, or true
   positive survival from an accessible closed class. Assumptions are stated
   explicitly: finite state/action sets, a closed absorbing extinction class
   `E`, a declared selection law (uniform enabled-event selection is one
   special case) and event-step process measure; no global clock, metric,
   spatial lattice or physical interpretation. No novelty is claimed for
   Perron–Frobenius, Collatz–Wielandt, finite absorbing-chain, QSD,
   phase-type or Doob h-transform theory.
3. **Advance, boundary, failure.** Advance: exact finite identities and
   rational bounds; a mechanism map for pure exponential, oscillatory and
   polynomial-times-exponential tails; exact conditions for exponential vs
   polynomial lifetime growth across families; exact counterexamples showing
   spectral radius and QSD mean do not determine the declared-start lifetime.
   Boundary: finite chains always absorb a.s. when `rho(Q)<1`; polynomial
   prefactors require reducibility/Jordan chains; positive survival requires
   an accessible closed class (`rho=1`). Failure would be conflating QSD mean
   with single-seed mean, treating finite exponential lifetimes as infinite
   persistence, or reporting decimal diagnostics as exact.
4. **Avoiding count/checklist progress.** The 629 verification checks, 11
   pytest tests and JSON tables are reproducibility scaffolding. The
   conceptual content is the exact mechanism separating spectral, structural
   and initial-state contributions to lifetime, and the counterexamples that
   delimit it.
5. **Unresolved and redirection.** Asymptotic scaling of the full Lane–C
   register world in `n`, exact closed-form spectral radii for larger
   registers, and infinite-state QSD theory (where Yaglom limits can depend
   on the starting state) remain open. Round-4 measurements should report
   declared initial laws and QSD/basin overlaps separately, not one lifetime
   scalar.

## 1. Operational setting

A finite local-event self-maintenance world has a finite set of live/organized
states `O` and a nonempty closed extinction class `E`; every event is enabled
on a declared subset and writes one site. Let `K` be the induced Markov kernel
under a declared event-selection law (uniform enabled-event selection, UES, is
the reference: at `x in O`, each enabled event has probability
`1/|E(x)|`). Partition `K` as

```
K = [ Q   d ]      Q: O x O substochastic,  d = 1 - Q 1,
    [ 0   1 ]      E absorbing (closed).
```

Thus `Q_xy` is the one-event probability of moving between live states and
`d_x` is the one-event extinction probability. All entries are exact rationals
when selection probabilities are rational. The event-step index `n` is the
declared process measure; no physical time or global clock is assumed. A
state `x in O` is a declared organizational state; whether `Q` describes a
particular autonomous self-maintenance rule family is a separate modelling
question.

For a row probability vector `mu` on `O`, let

```
tau = inf{n >= 1 : X_n in E},
S_n(mu) = P_mu(tau > n) = mu Q^n 1          (n >= 0),
f_n(mu) = P_mu(tau = n) = mu Q^{n-1} d      (n >= 1).
```

When `rho(Q)<1`, extinction occurs almost surely and all moments are finite;
if a reachable closed class disjoint from `E` exists, it appears as a block of
`Q` with spectral radius `1` and gives positive survival probability (this is
the finite graph criterion of Round 2 A2 in matrix form).

## 2. Exact finite identities (Theorem 1)

**Theorem 1 (finite substochastic identities).** Let `Q` be an `s x s`
substochastic matrix, `d=1-Q1`, and `mu` a probability row vector on `O`.

1. `S_n(mu)=mu Q^n 1` and `S_n(mu)-S_{n+1}(mu)=mu Q^n d = f_{n+1}(mu)`.
2. If `rho(Q)<1`, then `M=(I-Q)^{-1}` exists, `M=sum_{n>=0}Q^n`,
   ```
   E_mu[tau] = mu M 1 = sum_{n>=0} S_n(mu),
   E_mu[tau(tau-1)] = 2 mu (M^2-M) 1,
   Var_mu(tau) = 2 mu (M^2-M)1 + mu M1 - (mu M1)^2.
   ```
3. Let `F_mu(z)=sum_{n>=0}S_n(mu) z^n`. Then
   ```
   F_mu(z) = mu (I-zQ)^{-1} 1 = N_mu(z)/D(z),
   D(z)=det(I-zQ),  deg N_mu < s,
   ```
   and for `rho(Q)<1`, `E_mu[tau]=F_mu(1)=N_mu(1)/D(1)`.
4. The absorption probability generating function is
   `G_mu(z)=E_mu[z^tau]=z mu (I-zQ)^{-1}d = 1-(1-z)F_mu(z)`, so `G_mu(1)=1`
   when `rho<1`.

*Proof.* `P_mu(tau>n)=mu Q^n1` is the sum of probabilities of all length-`n`
paths staying in `O`. The flux identity is
`mu Q^n1-mu Q^{n+1}1=mu Q^n(I-Q)1=mu Q^n d`. Summing the tail gives the mean,
and `(I-Q)M=I` gives `QM=M-I`, hence `mu M Q M1=mu(M^2-M)1`; the factorial
moment identity follows from `G_mu''(1)=2F_mu'(1)` and
`F_mu'(1)=mu M Q M1`. The generating-function expression follows from the
Neumann series, and `D(z)=det(I-zQ)=z^s det(z^{-1}I-Q)` has degree `<=s`
with `D(0)=1`; polynomial division gives `deg N_mu<s`. ∎

These are exact rational identities when `Q` is rational. For a concrete
2-state primitive example (`Q=[[1/2,1/2],[1/4,1/4]]`, `rho=3/4`) the exact
mean vector is `(5,3)`, the variance from state 0 is `12`, and
`F_{e0}(z)=(1+z/4)/(1-3z/4)`, whose value at `z=1` is `5`.

## 3. Exact finite bounds (Theorem 2)

**Theorem 2 (rational spectral and lifetime bounds).** Let `Q >= 0` be
substochastic and `x>0` a positive vector. Define
`delta_i(x)=1-(Qx)_i/x_i` and the row defects `d_i=1-(Q1)_i`.

1. **Collatz–Wielandt bracket:**
   ```
   min_i (Qx)_i/x_i <= rho(Q) <= max_i (Qx)_i/x_i,
   min_i delta_i(x) <= 1-rho(Q) <= max_i delta_i(x).
   ```
   With `x=1`, `1-max_i d_i <= rho(Q) <= 1-min_i d_i`, equivalently
   `min_i d_i <= 1-rho(Q) <= max_i d_i`.
2. **m-step bounds.** For any integer `m>=1`, put
   `c_m=min_i (Q^m1)_i`, `C_m=max_i (Q^m1)_i`. Then
   ```
   c_m^{1/m} <= rho(Q) <= C_m^{1/m}.
   ```
3. **m-step lifetime bounds.** For a declared initial state `x` and `m>=1`
   with `C_m<1`,
   ```
   (sum_{j=0}^{m-1} S_j(x)) / (1-c_m)
      <= E_x[tau] <=
   (sum_{j=0}^{m-1} S_j(x)) / (1-C_m),
   ```
   with the lower bound `sum_{j<m}S_j(x)` when `c_m=0` (and infinite lower
   bound if `c_m=1`).
4. **Irreducible sharpness.** If `Q` is irreducible and its row sums are not
   all equal, the row-sum lower bound is strict, `rho(Q)>min_i (Q1)_i`;
   equality holds iff all row sums are equal. This is the matrix form of
   Darroch–Seneta's observation `rho > min_i(1-p_{i0})` for irreducible
   substochastic `Q`.

*Proof.* If `Qx >= a x` entrywise with `x>0`, then `Q^k x >= a^k x` and
`rho(Q)=lim_k ||Q^k||^{1/k} >= a` (for `a>=0`). If `Qx <= b x`, then
`Q^k x <= b^k x` and `rho<=b`. This proves (1). Applying it to `Q^m` gives
`c_m^{1/m}<=rho<=C_m^{1/m}`. For (3), write
`E_x[tau]=sum_{j=0}^{m-1} sum_{k>=0} e_x^T Q^{km+j}1`. Since
`c_m^k 1 <= (Q^m)^k1 <= C_m^k1`, monotonicity of `Q^j>=0` gives the bracket
termwise. For (4), irreducibility gives a strictly positive left Perron
vector `l`; if `Q1>=c1` with a nonzero difference then
`l^T(Q1-c1)=(rho-c)l^T1>0`, hence `rho>c`. ∎

These bounds require no eigenvalue computation or floating point: a rational
test vector `x` yields a rigorous rational interval for `rho(Q)` and exact
rational lifetime bounds. The same bound is used below to bracket the actual
Lane–C register world.

## 4. QSD, Yaglom limits and the Doob transform (Theorem 3)

A probability row vector `nu` on `O` is **quasi-stationary** (QSD) if
`P_nu(X_n in . | tau>n)=nu` for all `n>=0`. Setting `n=1` gives the
equivalent eigenvector equation `nu Q = rho nu` with `rho=nu Q1 in (0,1)` when
`nu` is positive and `Q` irreducible.

**Theorem 3 (QSD identities and conditioned process).**

1. If `nu Q = rho nu`, then for all `n>=0`, `S_n(nu)=rho^n`, the immediate
   extinction probability from `nu` is `nu d = 1-rho`, and
   ```
   E_nu[tau] = 1/(1-rho),     nu (I-Q)^{-1} = nu/(1-rho).
   ```
   Thus `1/(1-rho)` is the QSD mean lifetime and `nu/(1-rho)` is the expected
   visit vector from QSD.
2. If `Q` is irreducible and `rho(Q)<1`, there is a unique QSD: the normalized
   positive left Perron vector `l` of `Q` at `rho(Q)` (Darroch–Seneta eqs.
   (9)–(10); Blanchet–Glynn–Zheng Assumption 2.1).
3. If `Q` is primitive (irreducible and aperiodic), then
   `Q^n = rho^n r l^T + R_n` with `R_n=O(n^{k-1}|lambda_2|^n)`, `|lambda_2|<rho`,
   and normalization `l^T r=1`, `l^T1=1`. Hence
   `S_n(mu)=rho^n (mu^T r)+o(rho^n)` for every `mu` giving positive weight to
   the class, and `P_mu(X_n=. | tau>n) -> l` (the Yaglom limit) independent
   of `mu`. The leading survival coefficient is exactly `mu^T r`.
4. If `Q` is irreducible with period `d>1`, the unique QSD still satisfies
   `S_n(l)=rho^n`, but the conditional law from other initial states can
   oscillate with `n mod d`; a Yaglom limit from an arbitrary start need not
   exist (Darroch–Seneta p. 92 cyclic case; Foley–McDonald periodic QSD
   analysis).
5. **Doob h-transform.** If `Q r = rho r` with `r>0` and `rho>0`, then
   ```
   P^h_xy = Q_xy r_y / (rho r_x)
   ```
   is a stochastic matrix. With `l^T r=1` and `l^T1=1`, its stationary
   distribution is `pi^h_i = l_i r_i` (sums to 1), and `pi^h_i/r_i = l_i`.
   `P^h` is the Doob h-transform of `Q`; in the finite irreducible case it is
   the event-step specialization of the Q-process of Champagnat–Villemonais
   (2016, Theorem 3.1), whose kernel is
   `p~ = e^{lambda_0 t} eta(y)/eta(x) p` and invariant law `beta=eta alpha`
   (put `t=1`, `eta=r`, `e^{lambda_0}=1/rho`, `alpha=l`).

*Proof.* For (1), `nu Q^n1=rho^n`; the mean is the geometric series; and
`nu(I-Q)=(1-rho)nu` implies the visit identity. (2) is Perron–Frobenius for
nonnegative irreducible matrices combined with `Q^n->0`; (3) is the spectral
projection with the Perron root simple and strictly dominant for primitive
`Q`; (4) follows from the peripheral eigenvalues `rho e^{2 pi i k/d}`. For
(5), `sum_y P^h_xy=(Qr)_x/(rho r_x)=1`; stationarity:
`sum_i pi^h_i P^h_ij = sum_i l_i r_i Q_ij r_j/(rho r_i)=r_j (l^TQ)_j/rho=l_j r_j=pi^h_j`.
∎

**Exact primitive calibration.** For `Q=[[1/2,1/2],[1/4,1/4]]`:
`rho=3/4`, `l=(1/2,1/2)`, `r=(4/3,2/3)` (`l^Tr=1`),
`M=[[3,2],[1,2]]`, mean vector `(5,3)`, QSD mean `4=1/(1-3/4)`,
expected QSD visit vector `(2,2)=l/(1-3/4)`; the Doob transform is
`P^h=[[2/3,1/3],[2/3,1/3]]` with stationary `pi^h=(2/3,1/3)=l_i r_i`.
Survival from `e0` is `(4/3)(3/4)^n` for `n>=1` (leading coefficient
`e0^T r=4/3`), from `e1` is `(2/3)(3/4)^n`, and from QSD is `(3/4)^n`.
This is an exact finite instance of every assertion in Theorem 3.

## 5. Tail shapes and exponential vs polynomial lifetimes (Theorems 4–5)

### 5.1 Fixed finite chain: Jordan decomposition

Let `spec(Q)` be the eigenvalues of `Q`, and `m_lambda` the size of the
largest Jordan block at `lambda` that is visible to `mu` and `1`. Then
Jordan normal form gives the exact finite expansion

```
S_n(mu) = sum_{lambda in spec(Q)} sum_{j=0}^{m_lambda-1} c_{lambda,j}(mu)
         n^j lambda^n,
```

with rational or algebraic coefficients `c_{lambda,j}` determined by the
spectral projectors, and `f_n` obtained by differencing. This is the discrete
analogue of the continuous phase-type survival expansion
`S(t)=sum_k sum_{r<m_k} C_{kr} t^r exp(mu_k t)` (Aalen 1995, eq. (1),
p. 449) and of the Jordan-block tail `F(y) ~ c y^{n-1} exp(-lambda y)`
(Albrecher et al. 2022, eqs. (2.1)–(2.2), p. 4); the discrete PGF
`F(z)=N(z)/D(z)` with poles at reciprocals of eigenvalues is recorded for
discrete phase type in Greeuw (2009), Lemmas 2.3–2.4, pp. 8–9.

**Theorem 4 (finite tail classification).** For a finite substochastic `Q`
with absorption a.s. (`rho(Q)<1`):

1. `limsup_n S_n(mu)^{1/n} = rho(Q_accessible(mu))`, where `Q_accessible`
   is the spectral radius of the part reachable from `mu`; a finite chain has
   an exponential rate and no heavy power-law tail.
2. If `Q` is primitive, then `S_n(mu) = c_mu rho^n (1+o(1))` with
   `c_mu=mu^T r (l^T1)`. If `l^T1=1`, `c_mu=mu^T r>0`; the decay is pure
   asymptotic exponential and the Yaglom limit is `l`.
3. If `Q` is irreducible periodic with period `d>1`, peripheral eigenvalues
   `rho e^{2 pi i k/d}` produce `d` residue-class coefficients; `S_n` can
   oscillate and conditional laws from a fixed start need not converge. The
   QSD still has exact `S_n(l)=rho^n`.
4. If `Q` is reducible with a chain of `g` blocks sharing a dominant spectral
   radius `rho`, the expansion can carry a polynomial prefactor
   `n^{g-1}rho^n` and a mean multiplier `g`. Darroch–Seneta §9 (pp. 98–99)
   report Mandl's decomposable-`Q` result: the limit can depend on the initial
   distribution and dominant classes, with a power `n^{g-1}` counted by the
   number `g` of occurrences of the maximal characteristic root (the PDF OCR
   renders the exponent poorly; the explicit identity below is derived
   directly from Jordan form).

*Proof.* Jordan normal form gives the expansion; for primitive `Q`,
Perron–Frobenius gives `Q^n=rho^n r l^T+o(rho^n)` with `|lambda|<rho` for all
other eigenvalues; for periodic `Q`, the `d` peripheral eigenvalues have equal
modulus; reducibility allows a Jordan chain at the dominant eigenvalue. ∎

### 5.2 Family conditions and exact rational bounds

Now let `Q_N` be a size-indexed family of substochastic chains with absorption
a.s. for each finite `N`, and write `c_{m,N},C_{m,N}` for the `m`-step row
bound of Theorem 2 and `E_{i,N}` for the mean from state `i`.

**Theorem 5 (exact exponential/polynomial conditions).**

1. For every `m>=1` with `c_{m,N}<1` and `C_{m,N}<1`,
   ```
   (sum_{j<m} S_j(i)) / (1-c_{m,N}) <= E_{i,N} <=
   (sum_{j<m} S_j(i)) / (1-C_{m,N})
   ```
   for every state `i`.
2. **Exponential upper bound.** If for some fixed `m`, some `a>0` and all
   large `N`, `C_{m,N} <= 1-e^{-aN}`, then
   `E_{i,N} <= m e^{aN}` for every `i`.
3. **Exponential lower bound.** If `rho(Q_N) >= 1-e^{-aN}`, then
   `max_i E_{i,N} >= 1/(1-rho(Q_N)) >= e^{aN}`. If
   `c_{m,N} >= 1-e^{-aN}` for every start then
   `E_{i,N} >= e^{aN}` for every `i`.
4. **Polynomial bracket.** If for fixed `m`, constants `A,B>0` and `p,q>0`,
   ```
   1-c_{m,N} <= A N^{-p},       1-C_{m,N} >= B N^{-q},
   ```
   then
   ```
   (1/A) N^p <= E_{i,N} <= (m/B) N^q
   ```
   for every `i` and all large `N`; if `p=q` the lifetime is `Theta(N^p)`.
5. **Two distinct mechanisms.** Polynomial mean growth can arise either from
   a polynomially vanishing spectral gap `1-rho_N=Theta(N^{-p})` or from a
   dimension/Jordan structure growing at fixed `rho` (non-normal propagation).
   Neither `rho(Q_N)` alone nor the QSD mean alone determines the declared-start
   mean.

*Proof.* Part 1 is Theorem 2(3). The exponential/polynomial statements follow
by substituting the stated bounds into part 1 and using
`sum_{j<m}S_j(i) <= m`. Part 5 is witnessed by the exact models below. ∎

### 5.3 Exact counterexamples separating the notions

All entries are exact rationals; the models are in `a5_spectral/models.py`
and tabulated in `data/results.json`.

| model | `Q` / parameter | `rho` | QSD mean | declared-start mean | what it separates |
|---|---|---:|---:|---:|---|
| primitive 2-state | `[[1/2,1/2],[1/4,1/4]]` | `3/4` | `4` | `5` from `s0`, `3` from `s1` | QSD mean is not every state mean; exact leading coefficient |
| periodic 2-state | `[[0,1],[1/4,0]]` | `1/2` | `2` | `8/3` from `s0`, `5/3` from `s1` | unique QSD without Yaglom limit from `e0`; `S_{2k}=4^{-k}`, `S_{2k+1}=4^{-k}` |
| Jordan block `m` | `(1/2)I+(1/2)N`, `N^m=0` | `1/2` | `2` | `2m` from `s0` | fixed `rho`, mean multiplier `m`; tail `2^{-t} sum_{k<m} C(t,k)` |
| nilpotent shift `m` | superdiagonal `1` | `0` | `1` | `m` from `s0` | fixed `rho=0`, unbounded linear mean; finite-support step survival |
| unfold `eps=0` | `[[1/2,1/2],[0,1/2]]` | `1/2` | `2` | `4` from `s0` | repeated Perron root, Jordan block, polynomial tail `(1+n)2^{-n}` |
| unfold `eps=1/8` | `[[1/2,1/2],[1/8,1/2]]` | `3/4` | `4` | `16/3` from `s0` | arbitrarily small irreducible perturbation removes Jordan prefactor; `rho` jumps by `sqrt(eps/2)` |
| bottleneck A | `Q=[[0,2^{-N}],[0,1-2^{-N}]]` | `1-2^{-N}` | `2^N` | `2` from `entry` | exponential QSD timescale with bounded declared-start lifetime |
| bottleneck B | `q=1/N`, `p=1/N^2` | `1-1/N^2` | `N^2` | `1+N` from `entry` | QSD degree 2 vs entry degree 1 |
| bottleneck C | `q=1/2`, `p=2^{-N}` | `1-2^{-N}` | `2^N` | `1+2^{N-1}` from `entry` | entry and QSD both exponential but different coefficient |
| uniform `U(p_N)` | `(1-p_N)I_3` | `1-p_N` | `1/p_N` | `1/p_N` every state | `p_N=2^{-N}` exponential, `1/N` linear, `1/N^2` quadratic |
| bottleneck D | `[[0,1],[0,1]]` | `1` | `∞` | `∞` | accessible closed class: positive survival 1, not finite metastability |

For the Jordan family with `a=b=1/2`, the exact survival from `s0` is

```
S_t(s0) = 2^{-t} sum_{k=0}^{min(t,m-1)} C(t,k),
```

which equals `1` for `t<=m-1` and has leading polynomial degree `m-1` at
large `t`; the mean is `2m`, while the QSD `e_{m-1}` has mean `2`. The
nilpotent family is the `a=0,b=1` boundary: `Q^m=0`, `rho=0`, survival from
`s0` is `1` for `t<m` and `0` afterwards, and mean is `m`. Thus a spectral
radius of zero does not give a uniform lifetime bound across growing
dimensions, and a spectral radius near one does not force a long lifetime
from a declared starting state (bottleneck A).

For the periodic model `Q=[[0,1],[1/4,0]]`, `Q^2=(1/4)I`; from QSD
`l=(1/3,2/3)` the conditional law is constant and `S_n(l)=2^{-n}`, while
from `e0` the conditioned state alternates deterministically between `e0`
(even `n`) and `e1` (odd `n`), so no Yaglom limit exists from `e0` even
though the QSD is unique. For the unfold model, `Q_eps` has eigenvalues
`1/2 +/- sqrt(eps/2)`; at `eps=0` the characteristic polynomial is
`(x-1/2)^2` and the tail is polynomial, while at `eps=1/8` it is
`(x-3/4)(x-1/4)` and the tail is eventually dominated by `(3/4)^n` with
exact formula `S_n(e0)=(3/2)(3/4)^n-(1/2)(1/4)^n`. The spectral radius jumps
non-analytically as `1/2+sqrt(eps/2)` at `eps=0`.

### 5.4 What the bounds say about the exponential/polynomial question

* **Fixed finite model:** the tail is always a finite sum of `n^j lambda^n`
  terms. Pure `rho^n` (possibly times a constant) holds in the primitive
  case; periodic `Q` gives residue-class oscillation; reducible `Q` with a
  Jordan chain gives a polynomial prefactor and a mean multiplier. No finite
  fixed chain has a genuinely heavy power-law tail.
* **Growing family, spectral mechanism:** `U(p_N)={(1-p_N)I_3}` has
  `c_m=C_m=(1-p_N)^m`, `rho=1-p_N`, and `E_i=1/p_N` exact for every start.
  `p_N=2^{-N}` is exponential (`E=2^N`), `p_N=1/N` is linear (`E=N`), and
  `p_N=1/N^2` is quadratic (`E=N^2`). The exact m-step bounds of Theorem 5
  recover these classes from rational iterates alone.
* **Growing family, structural mechanism:** the nilpotent shift and Jordan
  families keep `rho` fixed (`0` and `1/2`) while their dimension `m` grows;
  `E_{s0}=m` or `2m` grows linearly. Here no fixed `m`-step bound can see the
  growth unless the bound index grows with dimension (`Q_m^m=0`), reflecting
  the non-normal transient propagation.
* **Initial-state overlap:** bottleneck A has `rho=1-2^{-N}` and QSD mean
  `2^N`, but entry mean exactly `2`; bottleneck B has QSD mean `N^2` and
  entry mean `1+N`. The QSD is a conditioning/snapshot notion; the declared
  initial law controls whether slow states are ever visited.
* **Persistence boundary:** if `rho=1` is attained by a reachable closed
  class (`Q=[[0,1],[0,1]]`), survival probability is positive (indeed 1 from
  `entry`) and the mean is infinite. Every finite `rho<1` model, including
  those with exponentially small `1-rho`, absorbs almost surely; finite
  exponential lifetimes are metastability, not persistence.

## 6. Exact calibration: the 12-state Lane–C register world

The self-contained reimplementation in `models.py` of the symmetric Lane–C
boundary-pathway/decay world with `n=2` nodes, complete pair `{01}` and
`L=2` has `2^2*3^1=12` states: 11 transient states plus the all-zero
extinction state. There are 7 one-site-write events (`grow_01`, two
`conduct`s, `renew_01`, `decay_edge_01`, `decay_node_0`, `decay_node_1`)
under uniform enabled-event selection. All 12 states reach the all-zero state
(reverse-BFS verified), so `rho(Q)<1` and extinction is almost sure.

Exact results (all in `data/results.json`):

* **Transient block `Q`:** 11×11 rational matrix; SCCs of the transient graph
  have sizes `1, 1, 9`. The singleton states are `001` (row sum `0`, defect
  `1`: all enabled events go to extinction) and `002` (row sum `1`). The
  principal 9-state SCC contains all states with at least one active node and
  edge state reachable; its spectral radius equals `rho(Q)`.
* **Characteristic polynomial of `Q`:**
  ```
  x^3 (6x^2 - 1)(108x^6 - 69x^4 + 3x^2 + 1) / 648
  = x^11 - (29/36)x^9 + (29/216)x^7 + (1/216)x^5 - (1/648)x^3.
  ```
  Thus `det(I-zQ) = D(z) = 1 - (29/36)z^2 + (29/216)z^4 + (1/216)z^6 - (1/648)z^8`,
  `D(1)=215/648`.
* **Exact mean vector from `(I-Q)^{-1}1`:** state `100` (the declared seed)
  has mean `136/43 = 3.162790697674...`; means range from `1` (state `001`)
  to `277/43 = 6.441860465116...` (state `112`); the full exact vector is
  `[1, 2, 136/43, 186/43, 226/43, 136/43, 186/43, 226/43, 179/43, 250/43,
  277/43]` in the state order `001,002,010,011,012,100,101,102,110,111,112`.
* **Exact seed survival generating function:**
  `F_{100}(z)=N(z)/D(z)` with
  `N(z)=1+(1/2)z-(11/36)z^2-(11/72)z^3-(1/54)z^4+(5/432)z^5+(7/432)z^6-(1/648)z^8`;
  `N(1)=85/81`, so `N(1)/D(1)=136/43` exactly. Seed survival probabilities
  `S_0..S_7 = 1, 1/2, 1/2, 1/4, 1/4, 7/48, 7/48, 47/576`.
* **Exact spectral bracket.** On the 9-state principal SCC, the positive
  rational vector
  `x=(1556/8285, 2809/9996, 3113/8807, 1556/8285, 2809/9996, 3113/8807,
  2480/9879, 4254/9605, 1602/3127)`
  gives exact Collatz–Wielandt bounds
  ```
  3842931/5136700 <= rho(Q) <= 1967438984/2629799845,
  0.748132263905 <= rho(Q) <= 0.748132595620.
  ```
  The exact characteristic polynomial root in this interval (checked only as
  a non-load-bearing numeric diagnostic) is `0.748132470807...`.
* **QSD mean bracket.** By Theorem 3(1),
  ```
  5136700/1293769 <= 1/(1-rho(Q)) <= 2629799845/662360861,
  3.970337826923 <= QSD mean <= 3.970343055943.
  ```
  The exact seed mean `136/43 = 3.162790697674...` lies strictly below this
  QSD-mean lower bound, while remaining inside the state-mean range `[1,
  277/43]`. Thus even in the actual register world, the QSD mean is not the
  lifetime of the declared single seed; the initial state has significant
  overlap with faster-decaying transient structure.
* **m-step exact bounds from the seed.** Using the full 11-state chain,
  `C_10=13433/124416`, `C_20=44617772467/7522959753216`,
  `C_30=148185409342674737/454884608478875222016` (with `c_m=0` because the
  one-way state `001` absorbs immediately), giving exact upper bounds
  `E_seed <= 3.363812475785...` (`m=10`), `3.172698551526...` (`m=20`) and
  `3.163331853659...` (`m=30`), all containing `136/43`; lower bounds are
  `sum_{j<m}S_j(seed)` (`3.000626929012...` at `m=10`, `3.153881656750...` at
  `m=20`, `3.162301351381...` at `m=30`). These are exact rational interval
  certificates independent of eigenvalue computation.

## 7. Primary-source literature ledger

Snippets were leads only. The following statements were read from the
indicated fetched primary pages; page numbers are the printed/PDF page
markers where available (for author PDFs without printed journal pagination,
locators are PDF page markers). Full books were not necessarily read beyond
the indicated locators.

1. **[read, primary journal article]** J. N. Darroch and E. Seneta (1965),
   “On Quasi-Stationary Distributions in Absorbing Discrete-Time Finite
   Markov Chains,” *Journal of Applied Probability* 2(1):88–100,
   DOI `10.2307/3211876`. PDF:
   `https://zhanghanjun.weebly.com/uploads/9/5/0/0/9500832/on_quasi-stationary_distributions_in_absorbing_discrete-time_finite_markov_chains.pdf`.
   Read pp. 88–99 (14-page extraction). Locators: p. 91 eqs. (9)–(10)
   (`d'Q = p d`, `p` maximum-modulus eigenvalue, `d=v` normalized left
   eigenvector); p. 92 non-cyclic expansion
   `Q^n = p_1^n w v' + O(n^k |p_2|^n)` (`k=m_2-1`), conditional limit `v`
   independent of initial law; p. 93 `p_1 > min_i(1-p_{i0})`;
   §9 pp. 98–99 decomposable `Q`, Mandl's limiting conditional distribution
   can depend on initial distribution/classes; exponent layout in OCR is
   imperfect, so no exact power formula is quoted from that OCR.
   *Use:* QSD left-eigenvector identity, non-cyclic/periodic distinction,
   row-defect lower bound, reducible dependence.
2. **[read, author PDF; published version metadata checked]** R. D. Foley and
   D. R. McDonald (2018), “Yaglom limits can depend on the starting state,”
   *Advances in Applied Probability* 50(1):1–34, DOI `10.1017/apr.2018.2`;
   preprint `arXiv:1709.07578`. Author PDF read:
   `https://www2.isye.gatech.edu/people/faculty/Robert_Foley/papers/yaglom.pdf`
   (51 pp.). Locators: p. 3 definitions of substochastic/irreducible/
   aperiodic; p. 5 §2.1 QSD `pi K=t pi`; p. 7 Lemma 1 (`K^{n+1}(x,S)/K^n(x,S)
   -> rho`) and Remark 1 (QSD gives geometric exit, mean `1/(1-t)`); p. 8
   Proposition 1 (Yaglom limit is `rho`-invariant QSD); pp. 11–14 periodic
   QSD and periodic Yaglom limits; p. 20 §3 Doob h-transform/twisted kernel
   `K~(x,y)=K(x,y)h(y)/(t h(x))`. The paper's counterexample shows that on
   countably infinite state spaces Yaglom limits can depend on the starting
   state; finite-state irreducibility avoids that pathology.
   *Use:* QSD definition, periodic Yaglom caveat, Doob h-transform, infinite
   boundary.
3. **[read, primary journal article]** J. Blanchet, P. Glynn and S. Zheng
   (2016), “Analysis of a stochastic approximation algorithm for computing
   quasi-stationary distributions,” *Advances in Applied Probability*
   48:792–811, DOI `10.1017/apr.2016.28`. PDF:
   `https://www-leland.stanford.edu/~glynn/papers/2016/BlanchetGlynnZheng16.pdf`.
   Locators: p. 794 Assumption 2.1 (`Q` irreducible, `Q^n->0`, unique
   positive probability `mu*` with `mu*Q=lambda*mu*`, `lambda* in (0,1)`);
   p. 796 Theorem 3.1 (convergence to `(mu*,1/(1-lambda*))`).
   *Use:* peer-reviewed statement of unique finite QSD and QSD mean
   `1/(1-lambda*)`.
4. **[read, primary journal article]** N. Champagnat and D. Villemonais
   (2016), “Exponential convergence to quasi-stationary distribution and
   Q-process,” *Probability Theory and Related Fields* 164 (2016);
   `arXiv:1404.1349v2`. PDF read:
   `https://arxiv.org/pdf/1404.1349` (48 pp.). Locators: p. 3 eq. (1.3)
   (`P_alpha(t<tau)=e^{-lambda_0 t}`), Theorem 1.3 (Q-process existence);
   p. 9 eq. (2.6) (`e^{lambda_0 t} alpha P_t=alpha`), Proposition 2.3
   (`eta` eigenfunction); p. 10 Theorem 3.1 (Q-process kernel
   `p~(x;t,dy)=e^{lambda_0 t} eta(y)/eta(x) p(x;t,dy)` and invariant
   `beta(dx)=eta(x) alpha(dx)`).
   *Use:* Doob h-transform/Q-process interpretation and conditioning on
   indefinite survival.
5. **[read, primary journal article]** O. O. Aalen (1995), “Phase Type
   Distributions in Survival Analysis,” *Scandinavian Journal of Statistics*
   22(4):447–463; JSTOR `4616373`. PDF:
   `https://bo.folk.ntnu.no/doktor/Slimacek/AalenPhaseTypeSJS.pdf`.
   Read pp. 447–456 of extraction. Locators: p. 449 eq. (1) gives the
   survival function as a finite sum of polynomial-times-exponential terms
   (the fetched OCR renders the factorial denominator imperfectly); the
   dominant nonzero eigenvalue is unique and real, the hazard is
   asymptotically `-mu_dom`, and exact exponentiality holds iff the initial
   law is the left eigenvector (QSD).
   *Use:* continuous-time phase-type/Jordan-block precedent for Theorem 4.
6. **[read, preprint]** H. Albrecher, M. Bladt, M. Bladt and J. Yslas (2022),
   “Continuous Scaled Phase-Type Distributions,” UNIL PDF
   `https://api.unil.ch/iris/server/api/core/bitstreams/d7cbe10a-5b6f-405b-a405-91c2cc8e4b97/content`.
   Read pp. 1–13. Locators: p. 4 eqs. (2.1)–(2.2): Jordan-block survival
   expansion and `F(y) ~ c y^{n-1} exp(-lambda y)` for largest real
   eigenvalue `-lambda` and Jordan block dimension `n`.
   *Use:* explicit Jordan-block polynomial predecessor; labelled preprint.
7. **[read, lecture notes]** N. Deniskin (2020), “Appunti di Perron–Frobenius,”
   43 pp., `https://poisson.phc.dm.unipi.it/~deniskin/pft_appunti.pdf`.
   Locators: Theorem 2.10 p. 5 (row-sum bounds
   `min R_i <= rho(A) <= max R_i`); Theorem 2.14 p. 6 (Collatz–Wielandt
   bracket for positive `x`); Theorem 2.26 pp. 11–12 (irreducible gives
   simple `rho` and positive eigenvectors); Theorem 2.37 p. 14 (primitive
   unique maximal-modulus root and power limit). Labelled lecture notes, not
   peer-reviewed; used only for theorem locators, with proofs given here.
8. **[read, tutorial]** SIAM LA21 tutorial, *Applied Nonlinear
   Perron–Frobenius Theory*, §1 “Linear mappings,”
   `https://ftudisco.github.io/siam-nonlinear-pf-tutorial/ch1/sec1/`:
   Perron–Frobenius statement and Collatz–Wielandt inf-max/sup-min formulas,
   with proof sketch. Supplementary locator only.
9. **[read, thesis]** S. Greeuw (2009), “On the relation between
   matrix-geometric and discrete phase-type distributions,” MSc thesis,
   DTU/UvA, `https://www2.imm.dtu.dk/pubdb/edoc/imm6944.pdf`.
   Locators: Lemma 2.3 p. 8 (`P(tau>n)=alpha T^n e`), Lemma 2.4 p. 9
   (rational PGF `H(z)=alpha_{m+1}+alpha z(I-zT)^{-1}t`), Corollary 2.6
   p. 11 (`E(X)=alpha(I-T)^{-1}e`). Labelled thesis; the identities are
   re-derived in Theorem 1 rather than relied on as load-bearing.
10. **[program internal, not external]** Round 2 notes A1, A2, A4 and their
    exact finite results (`notes/spontaneous_organization/round2/`), and
    `manuscript_necessary_fabric.md` operational framework. Used for the
    event-step local-event setting and prior exact register mean `136/43`
    cross-check; not treated as external literature.

**Novelty position.** No priority or novelty is claimed for
Perron–Frobenius, Collatz–Wielandt, finite absorbing-chain theory, QSDs,
phase-type tails, the Doob h-transform, or the known finite absorption
obstruction. A targeted search (terms including “self-maintenance extinction
Markov chain spectral radius quasi-stationary distribution”, “substochastic
matrix self-repair persistence lifetime exact bounds”, “autopoiesis extinction
Markov chain quasi-stationary lifetime”, “quasi-stationary distribution
self-maintaining organization extinction”) found standard QSD/phase-type
prior theory and no prior source for this exact A5 synthesis, counterexample
suite, or the exact rational Collatz bracket for the `n=2, complete, L=2`
register world. That search is a limited check, not an exhaustive priority
claim.

## 8. Validation manifest, scope and residual risks

**Product files (all under permitted paths):**

- `experiments/spontaneous_organization/round3/a_extinction_scaling/a5_spectral/substochastic.py`
- `experiments/spontaneous_organization/round3/a_extinction_scaling/a5_spectral/models.py`
- `experiments/spontaneous_organization/round3/a_extinction_scaling/a5_spectral/study.py`
- `experiments/spontaneous_organization/round3/a_extinction_scaling/a5_spectral/verify.py`
- `experiments/spontaneous_organization/round3/a_extinction_scaling/a5_spectral/test_a5_spectral_lifetime.py`
- `experiments/spontaneous_organization/round3/a_extinction_scaling/a5_spectral/data/results.json`
- `experiments/spontaneous_organization/round3/a_extinction_scaling/a5_spectral/README.md`
- `notes/spontaneous_organization/round3/A5_spectral_lifetime_theory.md`

No sibling A6 or `qsd/` files were modified. No files were staged.

**Commands run from `a5_spectral/`:**

```
PYTHONDONTWRITEBYTECODE=1 python3 study.py
# wrote data/results.json; status: pass; all component checks: [True, True, True, True, True, True]

PYTHONDONTWRITEBYTECODE=1 python3 verify.py
# VERIFY PASS: 629 exact checks, 0 errors

PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider test_a5_spectral_lifetime.py
# 11 passed
```

**What is exact vs diagnostic.** Every load-bearing number, identity, bound,
QSD vector, mean, survival value, generating function and register bracket is
computed with `fractions.Fraction` and/or sympy exact rational arithmetic.
Decimal strings in `data/results.json` are labelled renderings. The single
numerical spectral-radius diagnostic (`0.748132470807...`) uses sympy
`nroots` only to confirm that the exact rational bracket contains the root;
it is not load-bearing. There is no sampling or Monte Carlo.

**Scope limits and residual risks.**

1. The spectral/substochastic theory is finite-state. Infinite-state QSD
   theory has additional phenomena (Yaglom limits can depend on starting
   state; Foley–McDonald), and infinite persistence requires an infinite
   system or a closed non-extinct class; neither is developed as a new
   theorem here.
2. The exact register calibration is one small world (`n=2`, `L=2`); it
   confirms the exact finite identities and initial-vs-QSD separation but does
   not establish asymptotic scaling in `n` or `L` for the full Lane–C family.
   The register spectral radius is bracketed exactly, not expressed in closed
   algebraic form.
3. The register Collatz certificate vector was discovered with a numeric
   eigenvector approximation and then rounded to rationals; the certificate
   itself is verified by exact rational arithmetic, so no numeric value is
   load-bearing. The exact rational bracket is reproduced in `study.py` and
   independently recomputed in `verify.py`.
4. For the register world the global `c_m=min_i(Q^m1)_i` is `0` because of
   the one-way state `001`, so the exact m-step lower bound is the partial
   survival sum and is not tight relative to the QSD lower bound; the upper
   bound is tight (`3.16333...` at `m=30` vs exact `136/43=3.16279...`).
5. Reducible `Q` can have non-unique QSDs (the uniform family) and
   initial-class-dependent conditional limits (Darroch–Seneta §9); this note
   states uniqueness only under irreducibility and gives exact counterexamples
   where uniqueness/Yaglom convergence fail in the periodic or reducible
   cases.
6. No physical, quantum, gravitational, curvature, dimension, agency or
   evolutionary-selection claim is made; graph/kernel quantities are declared
   operational/representation-level objects, not physical geometry or time.
