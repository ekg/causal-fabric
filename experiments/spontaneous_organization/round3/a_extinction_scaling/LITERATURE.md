# Round 3 A6 — literature ledger and primary-source evidence

Evidence labels used here:

- **[read]** — full text or stated sections fetched and read in this session.
- **[secondary-read]** — the primary PDF was fetched but is a scanned image with no
  extractable text (or blocked), so the theorem statement is read from an
  accessible peer-reviewed source that states it; locator recorded.
- **[metadata]** — bibliographic metadata/abstract only.
- **[elementary]** — proved directly in the A6 note, no external theorem used.

No priority claim is made for the general birth–death formula (Doering et al.
2005; Ball et al. 2016) or for any contact-process theorem recalled below. The
A6 contribution is the explicit exact synthesis, the monomial exponent class
theorem, the matched-budget geometry comparison, and the measure-boundary
catalogue.

## 1. Exact birth–death extinction formulas and large-n SIS classes

### Doering, Sargsyan & Sander (2005)

C. R. Doering, K. V. Sargsyan, L. M. Sander, "Extinction times for birth-death
processes: exact results, continuum asymptotics, and the failure of the
Fokker–Planck approximation," *Multiscale Modeling & Simulation* 3(2):283–299
(2005), DOI 10.1137/030602800; arXiv:q-bio/0401016.

- Fetched/read: `https://ar5iv.labs.arxiv.org/html/q-bio/0401016` **[read]**.
- §2.1 "Extinction time": Eq. (10) absorbing/reflecting boundary conditions
  `tau_0 = 0`, `tau_R - tau_{R-1} = 1/mu_R`; Eq. (11)
  `-1 = lambda_n alpha_{n+1} - mu_n alpha_n`; Eq. (12) exact
  `alpha_m = 1/mu_m + sum_{j=1}^{R-m} (1/mu_{m+j}) prod_{i=1}^{j} rho_{m+i-1}`;
  Eq. (13) `rho_i = lambda_i/mu_i`; Eq. (14) `tau_n = sum_{m=1}^n alpha_m`;
  Eq. (15) explicit no-approximation mean formula.
- §2.2 "Expansion for large N": Eq. (19) supercritical exponential mean
  prefactor; Eq. (21) critical `C sqrt(pi rho(0)/(2 Phi''(0) lambda'(0) mu'(0)))
  sqrt(N) + log(Nx)/mu'(0) + O(1)`; Eq. (23) subcritical
  `(1/(mu'(0)(1-rho(0)))) log(Nx) + O(1)`.
- §3.1 SIS table (rates `lambda_n = Lambda n(1-n/N)`, `mu_n = n`, Eqs. (24)-(27)):
  supercritical `Lambda/(Lambda-1)^2 sqrt(2pi/N) exp(N(log Lambda - 1 + 1/Lambda))`;
  critical `1.5687 sqrt(pi/2) sqrt(N) + log(Nx) + O(1)`;
  subcritical `1/(1-Lambda) log(Nx) + O(1)`.
- Used for: exact formula Eq. (12)-(15) and the large-n SIS/complete-graph
  classes reproduced numerically in `data/results.json`.

### Ball, Britton & Neal (2016)

F. Ball, T. Britton, P. Neal, "On expected durations of birth–death processes,
with applications to branching processes and SIS epidemics," *Journal of
Applied Probability* 53(1):203–215 (2016), DOI 10.1017/jpr.2015.19;
arXiv:1408.0641.

- Fetched/read: `https://arxiv.org/html/1408.0641v1` **[read]**.
- §2 Generic model, Theorem 1: Eq. (2.7)
  `E[T] = sum_{n=1}^infty prod_{i=0}^{n-1} alpha(i)/(i+1)`; Eq. (2.8)
  `E[A_n] = prod_{i=0}^{n-1} alpha(i)/(i+1)`; Eq. (2.9) `E[S]`.
- §3.2.1, Eq. (3.11): SIS expected duration from one infective
  `E[T^(N)] = sum_{n=1}^N (N-1)!/(n(N-n)!) (lambda/N)^{n-1}`.
- Lemma 3: Eq. (3.12) subcritical limit `-log(1-lambda)/lambda`;
  Eq. (3.13) critical `sim (1/2) log N`; Eq. (3.14) supercritical
  `sqrt(2pi)/(lambda-1) exp({log lambda - 1 + 1/lambda}N)/sqrt(N)`.
- Used for: exact finite-n SIS formula checked against our complete-graph
  contact chain (`beta = lambda/N`), and the reported large-n classes.

## 2. Contact process: geometry thresholds, finite graphs, finite boxes

### Mountford, Mourrat, Valesin & Yao (2016)

T. Mountford, J.-C. Mourrat, D. Valesin, Q. Yao, "Exponential extinction time
of the contact process on finite graphs," *Stochastic Processes and their
Applications* 126(7):1974–2013 (2016), DOI 10.1016/j.spa.2016.01.001;
arXiv:1203.2972.

- Fetched/read: `https://arxiv.org/html/1203.2972v1` **[read]**.
- §1 Introduction: for a finite graph the contact process dies out; survival
  from finite nonempty sets positive iff supercritical. On `Z^d`: exists
  `lambda_c = lambda_c(Z^d)`; survives iff supercritical (and then strongly);
  on `(d+1)`-regular trees two thresholds `lambda_1(T_d) < lambda_2(T_d)`;
  for `lambda in (lambda_1, lambda_2]` weak survival (positive probability
  never to die out but each site eventually permanently healthy); `lambda >
  lambda_2` strong survival [attributed to Pemantle 1992].
- Explicit notation: `tau = tau^{\underline{1}}`, i.e. the extinction time
  started from full occupancy (`tau^A_G = inf{t: xi^A_t = 0}` is defined for
  general `A`, and `tau` without superscript denotes full occupancy).
- Finite boxes `{0,...,n}^d` regimes recalled in §1:
  - `lambda < lambda_c(Z^d)`: `tau/log n` converges in probability to a
    constant [reference DL88 in Mountford et al. §1];
  - `lambda = lambda_c(Z^d)`: `tau/n -> infinity` and `tau/n^4 -> 0` in probability
    [reference DST89 in Mountford et al. §1];
  - `lambda > lambda_c(Z^d)`: `lim log E[tau]/n^d` exists and
    `tau/E[tau] => Exp(1)` [references DS88, Mo93, Mo99 in Mountford et al.
    §1].
  All three are full-occupancy (`tau = tau^{\underline{1}}`) statements. In
  particular the critical finite-box bounds are not single-seed claims; for an
  arbitrary nonempty initial set `A`, Proposition 3.2(1) states only a
  stretched-exponential lower bound `P[tau^A >= e^{c n^alpha}] >= c` (and
  Theorems 1.1–1.3 are also stated for full occupancy `tau`).
  (Bracketed keys as printed in Mountford et al.; the reference list of the
  fetched PDF expands: [DL88] R. Durrett and X. Liu, “The contact process on a
  finite set,” Ann. Probab. 16:1158–1173 (1988); [DST89] R. Durrett,
  R. H. Schonmann and N. Tanaka, “The contact process on a finite set III: the
  critical case,” Ann. Probab. 17:1303–1321 (1989); [DS88] R. Durrett and
  R. H. Schonmann, “The contact process on a finite set II,” Ann. Probab.
  16:1570–1583 (1988). The other bracketed keys [Mo93], [Mo99] remain as
  printed in the introduction and were not expanded here.)
- Theorems 1.1–1.3: for `lambda > lambda_c(Z)` (the one-dimensional threshold
  stated in the theorem hypothesis), uniformly over trees of bounded
  degree and graphs with a bounded-degree spanning tree:
  `inf_T log E[tau_T]/n >= c`, `tau/E[tau] => Exp(1)`,
  `P(tau_T >= e^{c n}) -> 1`. (A ring `C_n` has a spanning path `P_n`, hence is
  covered by the spanning-tree class; a path is a tree.)
- Used for: matched-budget path/ring threshold and supercritical exponential
  class; finite-box subcritical/critical full-occupancy scaling; tree
  weak/strong survival. The initial-law boundary (critical scaling is not
  transferred to single seeds) is recorded in the A6 note §3.3.
- Matched-rate qualification: the finite-box critical statement is at fixed
  `lambda = lambda_c(Z)` and full occupancy `tau = tau^{\underline{1}}` on path boxes
  (`d=1`); it is not a near-critical statement for `lambda_n -> lambda_c`.
  Under A6 matched budget `B`, the path rate is
  `beta_n = B*n/[2*(n-1)]`, so at `B = 2*lambda_c` one has
  `beta_n = lambda_c*n/(n-1) > lambda_c` and finite-n critical budget
  `2*lambda_c*(n-1)/n < B`; only the monotone full-occupancy lower transfer
  (`tau/n -> infinity`, and `E tau/n -> infinity`) is used, while
  `tau/n^4 -> 0` is not transferred (note §3.3; `verify.py` check 24).

### Huang & Durrett (2020)

X. Huang, R. Durrett, "The contact process on random graphs and Galton–Watson
trees," *ALEA, Latin American Journal of Probability and Mathematical
Statistics* 17:159–182 (2020), DOI 10.30757/ALEA.v17-07; arXiv:1810.06040.

- Fetched/read PDF: `https://alea.impa.br/articles/v17/17-07.pdf` **[read]**
  (page numbers from extracted PDF; printed pages 159–182).
- p. 159–160 Introduction: Harris (1974) defined
  `lambda_c = inf{lambda : P(xi^0_t != empty for all t) > 0}` and proved
  `0 < lambda_c < infty` on `Z^d` (i.e. `lambda_c(Z^d)`); for `lambda >
  lambda_c(Z^d)`, all-infected law
  converges to a nontrivial stationary distribution.
- p. 160: star graph with `k` leaves, state `(i,j)` = infected leaves and hub
  indicator; two critical values on trees `lambda_1 < lambda_2` defined by
  positive survival and strong local survival (Pemantle 1992; Liggett 1996 for
  `d=2` gives `lambda_1 < 0.605 < 0.6609 < lambda_2`); weak survival in
  `(lambda_1, lambda_2]`.
- pp. 160–161 §1.1: exact star transition rates; Lemma 4 (Huang–Durrett 2019
  companion paper): with `K = lambda n/(lambda+1)` (n leaves),
  `E_{K,1} T_{0,0} <= (log n) e^{(1+eps) lambda^2 n}` for any `eps>0`.
- p. 162: log n prefactor matters when `lambda = O(1/sqrt(n))`.
- p. 163 Theorem 1.4: for Galton–Watson trees whose offspring distribution is
  subexponential, `lambda_2 = 0`.
- pp. 164–166 §1.3–1.4: finite-graph regimes on `{-n,...,n}` (subcritical
  `tau_n/log n -> gamma_1` in probability; supercritical
  `log tau_n / n -> gamma_2` in probability; metastability
  `tau_n/E tau_n => Exp(1)`); on a star with `n` leaves, if
  `lambda = alpha/sqrt(n)` then `E_{K,1} T_{0,0} <= e^{2 alpha^2} log n` and
  the time to go from `n` to `K` is `O(log n)`, so survival is `O(log n)`;
  therefore exponential star survival requires `lambda > 0` independent of `n`.
- Used for: star sparse-budget crossover (`beta ~ alpha/sqrt(N)` gives log
  scale), star model convention/lumping, tree thresholds, Galton–Watson
  `lambda_2=0` heavy-tail boundary.

### Jo (2025)

Y. Jo, "The Eyring–Kramers law for the extinction time of the contact process
on stars," *Electronic Journal of Probability* 30:1–36 (2025),
DOI 10.1214/25-EJP1393; arXiv:2405.09501.

- Fetched/read: `https://ar5iv.labs.arxiv.org/html/2405.09501` **[read]**.
- §1 Introduction: finite graphs absorb a.s.; exponential lifetime on growing
  graphs requires `lambda` fixed above the relevant threshold; for boxes of
  `Z^d` logarithmic lifetime for sufficiently small `lambda` and exponential
  for sufficiently large `lambda`.
- §2 Model: `S_N` = star with hub and `N` leaves; transitions
  `(1,n)->(1,n+1)` rate `lambda(N-n)`, `(1,n)->(1,n-1)` rate `n`,
  `(1,n)->(0,n)` rate `1`, `(0,n)->(0,n-1)` rate `n`,
  `(0,n)->(1,n)` rate `lambda n`.
- Theorem 2.1 Eq. (2.1): for `x in {0,1} x [eps N, N]`,
  `E_x tau_(0,0) = kappa_lambda N^{-1/(1+2 lambda)}
  ((1+lambda)^2/(1+2 lambda))^N (1+o(1))` with explicit
  `kappa_lambda`; Eq. (2.2):
  `lim_N sup_x (1/N) log E_x tau_(0,0) = 2 log(1+lambda) - log(1+2 lambda)`.
- Used for: star exponential log-rate `c_lambda` and finite-star metastability
  boundary. Note initial condition is macroscopic (`>= eps N` leaves); A6
  supplies an elementary subexponential-probability bridge to single-seed and
  uniform single-seed initial conditions (note §3.1): exact hit-probability
  recurrence, suppressed-leaf-death product only as an upper bound, and a
  polynomial `e^{-o(N)}` lower bound sufficient for the log-rate transfer.
  The exact `N=32, lambda=1, K=16` hit probability is `9502720/27544209`
  (below `e^{-1}` and below the suppressed-death upper bound `17/33`).

## 3. Critical extinction and elementary full-occupancy boundary

### Bezuidenhout & Grimmett (1990)

C. Bezuidenhout, G. Grimmett, "The critical contact process dies out,"
*Annals of Probability* 18(4):1462–1482 (1990), DOI 10.1214/aop/1176990627.

- Primary PDF fetched: `https://www.statslab.cam.ac.uk/~grg1000/papers/aop18-1462.pdf`
  **[secondary-read]**: the PDF is a JSTOR scan with no extractable body text.
- Theorem statement read from two accessible peer-reviewed locations:
  - S. Velasco, "Extinction and survival in inherited sterility," *ALEA* 23:43–61
    (2026), DOI 10.30757/ALEA.v23-03, §2.2, p. 46: "Recall that the contact
    process on `Z^d` exhibits a phase transition ... there is a
    `lambda_c(d) in (0,infty)` such that for any `lambda <= lambda_c(d)`, the
    contact process ... almost surely reaches the empty configuration
    (extinction), and for `lambda > lambda_c(d)`, with strictly positive
    probability, the process never reaches the empty configuration (survival)."
    Fetched/read `https://alea.impa.br/articles/v23/23-03.pdf` **[read]**.
  - Huang & Durrett (2020) p. 164: "Bezuidenhout and Grimmett (1990) ... showed
    that in `d>1` the contact process dies out at the critical value."
- Used for: extinction a.s. at `lambda = lambda_c(Z^d)` from finite seeds
  (all `d >= 1`; `d=1` specialization `lambda_c(Z)`).

### Harris (1974)

T. E. Harris, "Contact interactions on a lattice," *Annals of Probability*
2(6):969–988 (1974), DOI 10.1214/aop/1176996493.

- **[metadata]** plus statement read in Huang–Durrett (2020) pp. 159–160
  **[read]** and Velasco (2026) §2.2 **[read]**:
  `0 < lambda_c(Z^d) < infty`; survival from a single seed has positive
  probability iff `lambda > lambda_c(Z^d)`.
- Used for: existence/finiteness of the `Z^d` threshold and
  `lambda_c(Z^d) >= 1/(2d)` first-moment/branching comparison (elementary
  bound; `d=1` specialization `lambda_c(Z) >= 1/2`, also standard).

### Full-occupancy infinite lattice (`P^V(tau = infty) = 1`)

- **[elementary]** proof in A6 note §6: at `lambda=0`, sites recover
  independently at rate 1, so `sup_x T_x = infty` a.s. and every finite time
  has infinitely many infected sites a.s.; monotonicity in `lambda` extends
  `tau = infty` a.s. to every `lambda >= 0`. For `lambda <= lambda_c(Z^d)`,
  self-duality gives `P^V(x infected at t) = P^{x}(tau > t) -> 0`, so global
  survival coexists with local extinction (vanishing fixed-site probability).
  This is not a local-survival claim and not a limit of finite-box extinction
  probabilities.

### Standard/elementary

- **[elementary]** `gamma=0`, `0<lambda<1` monomial subcritical limit:
  `E_1(n)=(1/delta) sum_{j<=n} lambda^{j-1}/j^alpha ->
  (1/(delta*lambda)) Li_alpha(lambda)` (with the `1/lambda` factor). At
  `alpha=beta=0`, `delta=1`, `lambda=1/2`, exact finite values are
  `E_1(n)=2(1-2^{-n}) -> 2`, not `1`. Verified in
  `data/results.json` (`subcritical_limit_checks`), `verify.py` check 7 and
  `test_a6.py::test_gamma0_subcritical_limit_factor`.
- **[elementary]** harmonic-number maximum of `n` i.i.d. `Exp(1)` variables;
  first-moment bound `lambda_c(Z^d) >= 1/(2d)` giving `lambda_c(Z) >= 1/2`
  (standard branching-random-walk comparison; also stated in Swart lecture
  notes `https://staff.utia.cas.cz/swart/skripta.pdf` p. 46, **[metadata]**
  consulted as lead only).
- **[elementary]** `sum_{j=1}^n 1/j^beta` classes: `Theta(n^{1-beta})` for
  `0 <= beta < 1`, `log n` at `beta=1`, bounded for `beta>1`.
- Standard numerical estimate `lambda_c(Z) ~= 1.6489` (the `d=1` value) in the
  per-neighbour convention (`lambda` per oriented edge, recovery 1) is used only
  as a labelled non-load-bearing orientation; exact A6 path/ring thresholds are
  stated in terms of `lambda_c(Z)`, while general `Z^d` statements use
  `lambda_c(Z^d)`.

## 4. Prior-art separation / novelty position

- Exact birth–death means: Doering et al. (2005) Eqs. (12)–(15); Ball et al.
  (2016) Theorem 1 Eqs. (2.7)–(2.9). Not new.
- SIS/complete-graph large-n classes and constants: Doering et al. §2.2, §3.1;
  Ball et al. Lemma 3. Prior art.
- Contact-process finite-graph exponential lifetime and finite-box classes:
  Mountford et al. (2016) Theorems 1.1–1.3 and §1. Prior art.
- Star exponential rate: Jo (2025) Theorem 2.1; star sparse-budget upper bound:
  Huang–Durrett (2020) Lemma 4 and §1.4. Prior art.
- Critical extinction: Bezuidenhout–Grimmett (1990). Prior art.
- A6 additions (no broad priority claim): (i) exact *exponent class theorem*
  for the symmetric monomial count chain (`gamma = alpha-beta` trichotomy and
  critical `alpha` polynomial-to-bounded interpolation, plus basal-degree
  shift); (ii) the explicit matched-budget normalization `B=2 beta |E|/n` and
  exact small-n orbit-quotient/lumped tables for ring, path, grid, star,
  complete; (iii) the threshold ordering and finite-size/rate-crossing
  observations; (iv) the declared-measure boundary synthesis including the
  elementary full-occupancy infinite-lattice proof and the limit-order cautions.
  All such claims are scoped to the declared finite models and cited
  infinite-volume hypotheses; no physical/quantum/gravity lift is claimed.
