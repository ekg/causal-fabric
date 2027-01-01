# Lane F — Statistical and Asymptotic Theory (Team 1)

Living program: `SPONTANEOUS_ORGANIZATION_PROGRAM.md`. Governing vision:
`DIRECTION.md` (read in full first), `AGENTS.md`, and
`notes/spontaneous_organization/orientation.md`.

This record is additive. Artifacts live only under
`experiments/spontaneous_organization/lanes/f_statistical/`. All numbers below
are reproduced by `run_all.py` into `results.json` and independently checked by
`check_f_statistical.py` (49 checks, 15/15 tamper probes rejected).

---

## 0. Orientation record (required by AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions does a
   world of locally interacting components sustain distinctions and
   organization through interventions, and what resource, interaction,
   disturbance and rule-complexity conditions make sustained organization
   typical/persistent rather than merely existentially reachable? Lane F
   addresses the statistical/asymptotic slice: exact family thresholds,
   finite-size scaling, extinction vs persistence, typicality, nonvanishing
   probability, and finite recurrence vs infinite/growing persistence.
2. **Alternative explanations and assumptions.** Apparent organization can be
   supplied by: an explicitly chosen scheduler law (uniform words vs uniform
   enabled events vs uniform enabled sites), an event budget or conditioning
   on non-terminal histories, a supplied graph topology/interaction structure,
   initial raw sites, a fixed rate normalization, or a definition of threshold
   (invasion ratio, positive-density equilibrium, metastable lifetime,
   perturbation of an absorbing state). We declare every finite graph, rule
   set and rate convention; we never present a finite-`n` crossover as a sharp
   phase transition.
3. **What counts as advance, boundary, failure.** Advance: exact rational or
   symbolic family results connecting local rules to scaling laws,
   thresholds, extinction/persistence regimes and typicality, plus clean
   counterexamples separating definitions. Boundary: zero-goal topological
   obstructions (star), resource/threshold inertness (θ=3, single raw monomer),
   non-monotone finite-size typicality (cycle5 vs cycle6), and
   measure-dependent typicality. Failure: encoding the goal in the transition
   rules, reporting a single scalar as organization, or treating a
   quasi-stationary/metastable finite-`n` observation as infinite persistence.
4. **Avoiding count/checklist progress.** The target is an explanatory map of
   when organization is reachable, typical, maintainable and persistent as
   parameters vary; exact counts are evidence, not the goal. We deliberately
   include negative regimes and definition-dependence rather than only
   positive examples.
5. **Unresolved and possible redirection.** Exact infinite-volume thresholds
   are not available in closed form (contact process on Z: λ_c≈1.6488
   numerical); most multi-type/role-catalysed stochastic families are beyond
   exact solution; fairness/robustness (level 4) and unbounded cumulative
   organization (level 7) are not settled by this lane. The finite-size
   warnings redirect future work toward explicit scaling limits and
   definition-relative thresholds.

---

## 1. Declared model specializations

### 1.1 Deterministic generational local-event world `G_n`

Finite graph `G_n` (path, cycle, star, complete, grid 2×3) with `n` sites.
States `VAC=0, RAW=1, SCAF=2, ROLE=3`. Events are one-site writes reading the
site's graph neighbours:

- `nucleate_i`: `VAC→SCAF` if at least `θ` raw neighbours (default θ=2);
- `grow_i`: `VAC` or `RAW` → `SCAF` if an adjacent `SCAF`;
- `role_i`: `VAC` or `RAW` → `ROLE` if adjacent `SCAF`/`ROLE`
  (`scaffold_only` variant: only `VAC` and adjacent `SCAF`);
- `catalyze_i`: `VAC→SCAF` if adjacent `ROLE`;
- `disrupt_i` (only in disturbance section): non-`VAC` → `VAC`.

Initial condition supplies raw sites: `(0,2)` for path/cycle/complete/grid and
`(1,2)` for star (matching the Stage-1 calibration worlds). Goal:
`SCAF ≥ 3`, `ROLE ≥ 2`, and an alternating `SCAF–ROLE–SCAF–ROLE` simple path of
4 vertices. Under non-disrupt events, a site once written to `SCAF`/`ROLE` is
never rewritten.

### 1.2 Contact-process family

Finite graph `G_n`; continuous-time Markov chain `η_t ⊆ V`: each occupied site
recovers at rate `1`, each empty site becomes occupied at rate
`λ × (# occupied neighbours)`; optional spontaneous nucleation adds rate `ε`
per empty site. `λ` is the per-neighbour infection rate (equivalently per-edge
rate `β=λ` with recovery `δ=1`, so `τ=β/δ=λ` in the notation of Cator–Van
Mieghem). Where the literature uses per-edge rate `β/n` we convert explicitly.

---

## 2. Deterministic family: exact results

### R1. Finite termination bound (exact)

**Proposition 1.** Under non-disrupt events, every event writes one site and
never restores `VAC`/`RAW`. Hence each site can be written at most once, and
every disruption-free run on `n` sites terminates after at most `n` events.
Consequently, for `n=6`, L=6 terminal statistics equal the eventual outcome
probabilities of the absorbing non-disrupt dynamics.

Verified: on path, cycle, star, grid2x3 at `n=6`, every length-6
disruption-free word is terminal: totals/terminals `160/160`, `624/624`,
`3840/3840`, `2456/2456`.

### R2. Calibration reproduction for path6

Exact DP/enumeration reproduces the Stage-1 numbers:

| Budget L | total enabled disruption-free words | goal words | goal fraction |
|---|---:|---:|---:|
| 5 | 80 | 10 | 1/8 |
| 6 | 160 | 35 | 7/32 |

At L=6 all 160 words are terminal without disruption (125 fail the goal; 35
reach it); 5 end all-scaffold. Structure histogram:
`(scaffold,role) = (6,0):5, (5,1):25, (4,2):50, (3,3):50, (2,4):25, (1,5):5`.
This exactly matches the auditor-corrected Stage-1 record (`125` goal-failing,
`35` goal-reaching, `5` all-scaffold dead ends).

**Minimal goal events (BFS, n=6):** path 5, cycle 5, grid2x3 5, complete 5;
star: unreachable (`None`, 244 states explored). Thus existential reachability
(level 2) holds at budget 5 for path/cycle/grid/complete, but not star.

### R3. Size scaling and scaling laws

**Path/cycle saturation (exact DP, `n=5..12`):**

| family | n=5 | n=6 | n=7 | saturated (first n) | stabilized (total, goal) |
|---|---:|---:|---:|---:|---|
| path L=5 | 64/8 | 80/10 | 80/10 | n=6 | (80, 10), goal 1/8 |
| path L=6 | 0/0 | 160/35 | 192/42 | n=7 | (192, 42), goal 7/32 |
| cycle L=5 | 152/30 | 256/26 | 256/26 | n=6 | (256, 26), goal 13/128 |
| cycle L=6 | 0/0 | 624/212 | 1024/204 | n=7 | (1024, 204), goal 51/256 |

The exact equality across `n` is observed for all computed `n`; a locality
bound (only sites within distance `L` of initial raw sites can ever change)
explains why sufficiently large `n` cannot affect length-`L` counts, while
the sharper stabilization at `n=L+1` is recorded as an exact finite-range
observation, not proved for arbitrary `L`.

**Star — exact polynomial totals, exactly zero goal:** for `n=5..12` the DP
counts are fitted exactly by
`T_{L=5}(n) = 16(n−1)(n−2)(n−3)(n−4) = 384·C(n−1,4)` and
`T_{L=6}(n) = 32(n−1)…(n−5) = 3840·C(n−1,5)`, verified exactly at all
`n=5..12`; **goal count is 0 for every computed n and L**. Structural reason
(exact): the longest simple path in a star `S_n, n≥3` has 3 vertices
(leaf–hub–leaf), verified for `n=3..10`, so no alternating 4-vertex simple
path exists. This is a topological obstruction, not a finite-size effect.

**Complete graph — exact polynomials (verified `n=5..12`):**

- L=5 total: `2(n−2)(n−3)(n−4)(68n²−533n+1160)`;
  goal: `(n−2)(n−3)(n−4)(43n²−307n+616)`.
- L=6 total: `4(n−2)(n−3)(n−4)(n−5)(132n²−1265n+3340)`;
  goal: `10(n−2)(n−3)(n−4)(n−5)(27n²−240n+598)`.

Leading behavior: goal fraction tends to `43/136 ≈ 0.3162` (L=5) and
`45/88 ≈ 0.5114` (L=6) as `n→∞`. Sample exact counts:
`(n,L,goal/total)`: `(6,5,7728/19680=161/410)`,
`(8,5,109440/299520=19/52)`, `(8,6,1461600/2401920=1015/1668)`,
`(12,6,80942400/144506880)`. Goal fractions decrease with `n` toward the
limit for L=6 (`0.6474` at n=6, `0.6085` at n=8, `0.5601` at n=12): a
finite-size caution against extrapolating small-`n` typicality.

**Grid 2×3 (n=6):** L=5 `1040/172` (goal `43/260`); L=6 `2456/1054`
(goal `527/1228`).

### R4. Typicality depends on the endogenous law (exact fractions)

Three explicitly defined laws (terminal states absorbing): (i) `word` =
uniform over fully enabled length-L words; (ii) `event_uniform` = choose
uniformly among enabled non-disrupt actions at each state; (iii)
`site_uniform` = choose uniformly among sites with ≥1 enabled action, then
uniformly among enabled actions at that site.

| world | L | word | event_uniform | site_uniform |
|---|---:|---:|---:|---:|
| path6 | 5 | 1/8 | 1/8 | 1/8 |
| path6 | 6 | 7/32 | 7/32 | 7/32 |
| path7 | 6 | 7/32 | 7/32 | 7/32 |
| cycle6 | 5 | 13/128 | 13/128 | 13/128 |
| cycle6 | 6 | **53/156** | **11/32** | **11/32** |
| star6 | 5 | 0 | 0 | 0 |
| grid2x3 | 5 | **43/260** | **2123/12960** | **107/648** |
| grid2x3 | 6 | **527/1228** | **327853/777600** | **13109/31104** |

The three laws coincide on path6/path7 up to L=6, but split on cycle6 (L=6)
and grid2x3 (L=5,6). "Probability of spontaneous organization" is therefore
not a single scheduler-free number in general; the law must be declared.
For the `n=6` worlds, by Proposition 1 the L=6 values are also the exact
eventual (terminal) goal probabilities under the corresponding absorbing laws.

### R5. Resource, threshold and rule-complexity boundaries (path6)

| variant | L=5 total/goal | L=6 total/goal |
|---|---:|---:|
| baseline | 80/10 | 160/35 |
| no catalysis | 37/0 | 50/0 |
| θ=1 | 584/79 | 1120/310 |
| θ=3 | 0/0 | 0/0 |
| role `scaffold_only` | 17/1 | 25/5 |
| single raw monomer | 0/0 | 0/0 |

Exact boundaries: `θ >` number of co-located raw neighbours ⇒ no nucleation
and (with no scaffold initially) no non-disrupt event at all; a single raw
monomer with θ=2 is inert. Catalysis is required for reaching the
alternating-chain goal within 6 events in this rule set; a stricter role rule
sharply reduces both total and goal words. These are negative regimes, not
merely small probabilities.

### R6. Disturbance: exact rational hitting probabilities

Path4, reduced goal `scaffold+role ≥ 2` and `role ≥ 1`; every enabled
non-disrupt event weight 1, every `disrupt` event weight `d`. Exact solution
of the harmonic system over reachable states (119 states):

| d | exact h(d) | decimal |
|---:|---|---:|
| 1/4 | 23677648/36702325 | 0.645127 |
| 1/2 | 3223/7122 | 0.452541 |
| 5/8 | 22103689408/57104528143 | 0.387074 |
| 3/4 | 125934800/376207433 | 0.334748 |
| 1 | 6139/23860 | 0.257293 |
| 2 | 16865/147144 | 0.114616 |
| 4 | 2612/63725 | 0.040989 |

The sequence is monotone decreasing (verified exact rational inequalities;
expected by coupling: raising `d` can only speed disruption). Exact bracket
for `h(d)=1/2`: `d* ∈ (1/4, 1/2)` since `h(1/4)>1/2>h(1/2)`. This gives a
concrete finite-world disturbance threshold with exact rational evidence.

---

## 3. Contact-process family: exact results and asymptotics

### R7. Finite-`n` extinction is certain; exact recurrence

**Proposition 2 (elementary finite absorption).** On every finite graph with
`ε=0`, the all-empty state is absorbing and reachable from every state;
absorption occurs almost surely with finite expected time for every `λ>0`.
Thus infinite persistence has probability 0 in every finite world; statements
about "persistence" in finite worlds can only be metastable lifetimes or
stationary mass with `ε>0`.

For `K_n` with per-neighbour `λ` (birth `b_k=λk(n−k)`, death `d_k=k`), the
exact expected time to hit 0 from state `k` satisfies
`Δ_k := t_k−t_{k−1}`, `Δ_n=1/d_n`, and
`Δ_k = 1/d_k + (b_k/d_k)Δ_{k+1}`; hence
`E_1 = Δ_1 = Σ_{j=1}^n (λ^{j−1}/j)·(n−1)!/(n−j)!`.
For `n=6` this is the exact rational function
`E_1(λ) = (120λ⁵+144λ⁴+90λ³+40λ²+15λ+6)/6`; at `λ=2/6` it is `1705/486`.

With the natural finite-size scaling `λ=c/n`:

- `c<1`: `E_1 → −log(1−c)/c` (bounded, subcritical). Exact `c=1/2`:
  `E_1=1.26455` (n=6), `1.36286` (n=40), limit `−log(1/2)/(1/2)=1.38629`.
- `c=1`: `E_1 = Θ(log n)` (critical); exact `E_1/log n`:
  0.9445 (n=6), 0.7423 (n=20), 0.6555 (n=80), consistent with
  `(1/2)log n + O(1)` from the term sum
  `Σ_j (1/j)∏_{m=1}^{j−1}(1−m/n)` (split at `j≍√n`).
- `c>1`: `(1/n)log E_1 → g(c) = log c − 1 + 1/c`. The exact term ratio
  `T_{j+1}/T_j = c(1−j/n)·j/(j+1)` peaks at `j*≈n(1−1/c)`; Stirling/Laplace
  gives `g(c)>0`. Numerics: `c=3/2`, n=40: `(1/n)logE_1=0.07215` vs
  `g(3/2)=0.07213`; `c=2`, n=120: `0.18101` vs `g(2)=0.19315` (slow
  `O(log n/n)` convergence — a finite-size caution).

### R8. Stationary organization with spontaneous nucleation (`ε>0`)

For `K_n`, with nucleation `ε` per empty site: birth
`b_k=(n−k)(λk+ε)`, death `d_k=k`, and exact product form
`π_k = π_0 ∏_{j=1}^k ((n−j+1)(λ(j−1)+ε))/j`.
Exact example `n=6, c=1/2 (λ=1/12), ε=1/20`:
`π = (27000000, 8100000, 2700000, 780000, 175500, 26910, 2093)/38784503`;
sum = 1; `π(k≥3)=984503/38784503≈0.0254`; mean `≈0.4303`. For `ε→0` at
fixed `n`, `π→δ_0`; for any `ε>0` the chain is irreducible and every state
(including all-empty and organized states) is visited infinitely often a.s. —
**finite recurrence, not permanent persistence**.

For subcritical `c<1` at fixed small `k` as `n→∞` with `nε→0`, the weights
satisfy `b_k/d_{k+1}→ck/(k+1)`, giving the limiting low-density law
`π_k ∝ c^{k−1}/k` (`k≥1`), i.e. a logarithmic-series law conditional on
nonempty; organized mass `π(k≥3)` is `O(nε)` and vanishes as `ε→0`, while a
rare large excursion to macroscopic organization has probability exponentially
small in `n`. Order of limits `ε→0` vs `n→∞` matters.

Finite-`n` nucleation "thresholds" `ε_c(n)` defined by
`π(k≥n/2)=1/2` (roots of exact rational polynomials, numerical values):

| c | n=6 | n=8 | n=10 |
|---|---:|---:|---:|
| 1/2 | 0.560881 | 0.599045 | 0.624503 |
| 1 | 0.403414 | 0.419773 | 0.431639 |

They drift with `n`: there is **no sharp finite-`n` threshold**. In the fluid
limit with `λ=c/n→0` and fixed `ε`, the fixed point is `ρ*=ε/(1+ε)`, which
crosses `1/2` at `ε=1`; finite `n` rounds and shifts this.

### R9. Star graph: exact ladder-chain times and threshold obstructions

Exact expected extinction times from hub-infected `(1,0)` and one-leaf `(0,1)`
for `S_N`, `λ=1` (rational linear solve over `2N+1` transient states):

| N | E(1,0) | E(0,1) | (1/N)log E(1,0) |
|---:|---:|---:|---:|
| 1 | 1.5000 | 1.5000 | 0.4055 |
| 2 | 2.0714 | 1.8036 | 0.3641 |
| 4 | 3.5495 | 2.5934 | 0.3167 |
| 6 | 5.7572 | 3.7751 | 0.2917 |
| 8 | 9.2202 | 5.6238 | 0.2777 |
| 10 | 14.8188 | 8.6003 | 0.2696 |

Prediction (Jo, Thm 2.1): `E_x τ ≈ κ_λ N^{−1/(1+2λ)}·((1+λ)²/(1+2λ))^N`
for fixed `λ>0`, exponent `c_λ=2log(1+λ)−log(1+2λ)`; at `λ=1`,
`c_1=0.28768`. The exact values approach the predicted rate slowly from
above/below due to the `N^{-1/3}` prefactor (`N=10`: exact 14.82 vs leading
asymptotic `κ N^{-1/3}(4/3)^N≈11.68`); we do not claim tight finite-`N`
agreement. Small `λ` (λ=1/2 and 1/4, `N≤12`) also approaches `c_λ` only
slowly (λ=1/2, N=12: 0.1264 vs 0.1178).

**Threshold-definition caution for the star.** The NIMFA/spectral first-order
threshold is `τ_c^{(1)}=1/√N`, and Cator–Van Mieghem's exact modified-SIS
analysis gives `τ_c = τ_c^{(1)}·√(½ log N + 3/2 log log N)` (their p. 1), with
the explicit warning that at `τ=C/√N` the SIS dies out exponentially fast.
Huang–Durrett (`arXiv:1810.06040`, Section 1.4, eq. (4)) show that for
star with `k` leaves and `λ=α/√k`, `E_{K,1}T_{0,0} ≤ e^{2α²} log k`, so
survival there is only `O(log k)`; they conclude one needs `λ>0` independent
of `n` for exponential-scale prolonged persistence. Thus "the threshold" on
the star is definition-dependent; interaction structure changes scaling
qualitatively (complete graph `λ~c/n`; star algebraic/logarithmic crossovers;
path/cycle positive limiting `λ_c(Z)`).

### R10. Path/cycle exact extinction times and small-`n` caution

Exact `E[τ]` from full occupancy (`2^n−1` transient states, rational solve):

| graph | n | λ=1/2 | λ=2 |
|---|---:|---:|---:|
| path | 4 | 19239/6854 ≈ 2.8070 | 21177/2960 ≈ 7.1544 |
| path | 5 | 3.2041 | 10.4491 |
| path | 6 | 3.5453 | 14.5063 |
| path | 7 | 3.8443 | 19.4347 |
| cycle | 4 | 139/44 ≈ 3.1591 | 635/52 ≈ 12.2115 |
| cycle | 5 | 3.5500 | 18.8836 |
| cycle | 6 | 3.8765 | 27.4843 |

These exact finite values show the right monotonic trends (increasing in `n`
and `λ`) but **cannot distinguish logarithmic from exponential scaling at
`n≤7`**. Rigorous asymptotics require `n→∞`: for the contact process on
bounded-degree graphs with `λ>λ_c(Z)`, `E[τ] ≥ exp(c_λ n)` uniformly
(Mountford–Mourrat–Valesin–Yao, Thm 1.1/1.3) and
`τ/E[τ]⇒Exp(1)` (Thm 1.2); for `λ<λ_c` on intervals,
`τ/log n→γ_1(λ)` and for `λ>λ_c`, `(log τ)/n→γ_2(λ)` (Huang–Durrett
Section 1.3). `λ_c(Z)≈1.6488` is numerical, not a closed-form exact value.

### R11. Finite recurrence vs infinite/growing persistence (synthesis)

- **Finite absorbing world (`ε=0`)**: extinction a.s., finite mean; no
  infinite persistence. Metastable exponential lifetime can grow with `n`
  (above the relevant threshold) while every fixed-`n` chain still dies.
- **Finite irreducible world (`ε>0`)**: positive recurrent; every state
  recurs infinitely often a.s. — finite recurrence coexists with extinction
  episodes; stationary organized mass is positive at every time but may be
  exponentially small in `n` below the effective threshold.
- **Infinite lattice** (`Z^d`, `d≥1`, `ε=0`): a genuine phase transition;
  `λ>λ_c(Z^d)` gives positive probability of never going extinct (infinite
  persistence), `λ<λ_c` extinction a.s. (Harris 1974; standard). On infinite
  trees two thresholds `λ_1<λ_2` separate weak and strong survival
  (Pemantle 1992, as restated in Huang–Durrett §1).
- **Growing family**: complete graph `λ=c/n` with `c>1` has exponentially
  growing mean extinction time `exp(g(c)n)` even though each finite chain
  absorbs; `c<1` has bounded `E_1`; `c=1` has `Θ(log n)`. Growing `n` is not
  the same as an infinite system: persistence is a lifetime scaling statement,
  not positive probability of eternal survival.

---

## 4. Negative regimes and finite-size cautions (collected)

1. **Topological obstruction:** star has no 4-vertex simple path; goal is
   impossible at every `n`, `L`. More generally, target shape semantics can be
   excluded by interaction topology alone.
2. **Resource/threshold obstruction:** θ exceeds available co-located raw
   neighbours (`θ=3` on path; single raw monomer with θ=2) ⇒ no non-disrupt
   activity; zero probability of organization, not small probability.
3. **Rule-complexity dependence:** disabling catalysis removes the goal at
   L≤6 on path6; `scaffold_only` reduces goal words to 1/17 and 5/25. Named
   necessity claims are rule-conditioned.
4. **No sharp finite-`n` contact-process threshold:** all finite `ε=0` chains
   absorb; finite-`n` nucleation thresholds drift (`0.561→0.624` for c=1/2,
   n=6→10); crossover depends on the observable chosen (R₀, density, lifetime,
   stationary mass).
5. **Slow convergence of exponents:** complete `c=2` at n=120 gives
   `(1/n)log E_1=0.1810` vs asymptotic `0.1931`; star `N=10` gives
   `(1/N)logE=0.2696` vs `0.2877`. Moderate-`n` numerics can mislead.
6. **Finite-size non-monotonicity of typicality:** cycle5 L=5 goal fraction
   30/152≈0.197 vs saturated cycle6+ 26/256≈0.102; complete L=6 goal fraction
   decreases with `n` toward 45/88. "Larger `n` ⇒ more/less typical" is not
   monotone in general.
7. **Scheduler-law dependence:** cycle6 L=6 and grid2x3 split word/event/site
   fractions; path6 coincidence is special to that world/budget.
8. **Word-budget conditioning:** counting length-L words excludes runs that
   terminate earlier; Proposition 1 shows all n=6 runs terminate by L=6, but
   for n>6 length-L word fractions are conditioned on surviving L steps, which
   differs from eventual goal probability.

---

## 5. Relation to the seven program levels

- **Level 1/2 (planner/existential reachability):** path6 reaches goal in 5
  events (BFS), but star is unreachable (topology), θ=3 and single raw monomer
  are inert.
- **Level 3 (typical endogenous):** exact fractions under three laws; path6
  L=5 1/8, L=6 7/32; cycle6/grid split by law; star 0. Endogenous typicality
  is law- and budget-relative, not intrinsic.
- **Level 4 (fair-schedule robustness):** not settled; Proposition 1 shows
  disruption-free runs on n=6 are all terminal by L=6, and only 35/160 path6
  words reach goal, so broad fair schedule classes cannot guarantee the goal
  in this finite world. Exact fair-schedule classes remain open.
- **Level 5 (self-maintaining under disturbance):** exact disturbance hitting
  probabilities decrease in `d` (`h(1)=6139/23860`), bracket `d*∈(1/4,1/2)`;
  finite absorbing contact process always dies; with nucleation `ε>0`
  stationary organized mass is positive but finite recurrence includes empty
  visits, and below threshold the mass vanishes exponentially in `n`.
- **Level 6 (self-enabling):** deterministic catalysis/role propagation shows
  rule-conditioned enablement (catalysis required on path6 at L≤6), but exact
  unbounded self-enabling is not established here.
- **Level 7 (unbounded cumulative):** contact process growing-family results
  (exponential lifetime `exp(g(c)n)` for complete `c>1`; star `exp(c_λ N)`
  fixed `λ>0`; path exponential above λ_c(Z)) are persistence results, not
  accumulation of organization; no claim of level-7 cumulative development.

---

## 6. Literature evidence and prior-art separation

Primary sources read directly (fetched full text/PDF):

- **Jo, Y. (2025).** "The Eyring–Kramers law for the extinction time of the
  contact process on stars." *Electron. J. Probab.* 30:1–36;
  arXiv:2405.09501v3, DOI 10.1214/25-EJP1393. Read: Section 2 transition rates
  of the `(o,n)` ladder chain; Theorem 2.1: for fixed `λ>0`,
  `E_x τ_(0,0)=κ_λ N^{−1/(1+2λ)}((1+λ)²/(1+2λ))^N(1+o(1))` uniformly for
  `x∈{0,1}×[εN,N]`; eq. (2.2):
  `(1/N)log E_x τ → 2log(1+λ)−log(1+2λ)`. Abstract notes detailed asymptotics
  previously available only for complete graphs.
- **Huang, X. and Durrett, R. (2020).** "The contact process on random graphs
  and Galton–Watson trees." *ALEA* 17:159–182; arXiv:1810.06040v3. Read:
  Section 1.1 star ladder rates; Section 1.3 finite graphs
  (`τ_n/log n→γ_1` subcritical, `(log τ_n)/n→γ_2` supercritical,
  `τ_n/Eτ_n⇒Exp(1)`); Section 1.4 threshold discussion: Wang et al. (2003)
  infer `λ_c(n)=1/Λ(n)` and star `1/√n`; eq. (4)
  `E_{K,1}T_{0,0}≤(log n)e^{(1+ε)λ²n}`; for `λ=α/√n` they record
  `E_{K,1}T_{0,0}≤e^{2α²}log n` (O(log n) survival) and conclude `λ>0`
  independent of `n` is needed for exponential-scale survival.
- **Mountford, T., Mourrat, J.-C., Valesin, D., Yao, Q. (2016).**
  "Exponential extinction time of the contact process on finite graphs."
  *Stochastic Processes and their Applications* 126(7):1974–2013;
  arXiv:1203.2972. Read: Theorem 1.1
  `inf_{T∈Λ(n,d)} log E[τ_T]/n ≥ c` (for `d≥2, λ>λ_c(Z)`), Theorem 1.2
  `τ/E[τ]⇒Exp(1)`, Theorem 1.3
  `inf_T P[τ_T≥e^{cn}]→1`.
- **Cator, E. and Van Mieghem, P. (2013).** "Susceptible-infected-susceptible
  epidemics on the complete graph and the star graph: Exact analysis."
  *Phys. Rev. E* 87, 012811; DOI 10.1103/PhysRevE.87.012811 (TU Delft PDF
  extracted, 14 pp.). Read p. 1: effective rate `τ=β/δ`; modified SIS (MSIS)
  forbids healing of a single infected node; star threshold
  `τ_c=α τ_c^{(1)}`, `α=√(½ log N + 3/2 log log N)`, `τ_c^{(1)}=1/√N`
  (inverse spectral radius), and "if τ=C/√N then the SIS process dies out
  exponentially fast." Read pp. 2–5: complete graph exact product-form π_i,
  star ladder rates (their Eq. (8)).
- **Hordijk, W., Hein, J., Steel, M. (2010).** "Autocatalytic sets and the
  origin of life." *Entropy* 12(7):1733–1742, DOI 10.3390/e12071733.
  Citation and RAF framework verified via publisher record; Section 2 RA/F/RAF
  definitions were read in the prior Stage-1 primary-source note (not
  independently re-read here). Context for "probability/typicality of
  spontaneous organization" in chemical reaction networks.

Citation/abstract-level evidence (not full-text verified here; qualifications
preserved):

- **Pemantle, R. (1992).** "The contact process on trees." *Ann. Probab.*
  20(4):2089–2116. Two critical values `λ_1<λ_2`, weak vs strong survival;
  the `(b+1)`-regular tree asymptotics `λ_1≈1/b`,
  `1/(2√b)<λ_2<e/√b` are from search-result snippets (PDF fetch returned
  403); the `λ_1<λ_2` and two-threshold statements are cross-checked in the
  read Huang–Durrett text (§1, Thm 3.2 restatement).
- **Darroch, J. N. and Seneta, E. (1965).** "On quasi-stationary distributions
  in absorbing discrete-time finite Markov chains." *J. Appl. Probab.*
  2(1):88–100, DOI 10.2307/3211876. Citation and abstract verified; used only
  for the standard finite-state QSD context (we do not compute QSD eigenvalues
  here).
- **Evans, J. W. (1993).** "Random and cooperative sequential adsorption."
  *Rev. Mod. Phys.* 65(4):1281–1329, DOI 10.1103/RevModPhys.65.1281.
  Contextual analogy only for terminal jamming/dead ends (exact 1D dimer
  coverage `1−e^{−2}` from RSA literature, snippet-level); our "all 160 path6
  words terminal, 5 all-scaffold" is an exact finite-enumeration result of our
  own, not imported from RSA.
- **Hordijk–Steel threshold convention** (`P_n=0.5` reference) and
  template-catalysis scaling from search snippets; not used as a load-bearing
  claim here.

**Novelty statement.** The contact-process thresholds, extinction-time
asymptotics, star Eyring–Kramers law, complete-graph birth–death product form,
and QSD facts are established literature (some classical). The deterministic
generational path6 numbers reproduce the Stage-1 discovery exactly, now
embedded in a size/resource/rule/disturbance family with exact polynomials,
typicality-law comparisons, and negative regimes. No claim of new general
mathematics is made; the contribution is the exact family synthesis and the
finite-size/definition cautions for the Spontaneous Organization program.

---

## 7. Open questions and residual risks

- Exact infinite-volume critical values (e.g. `λ_c(Z)`) have no closed form;
  our exact results do not replace rigorous `n→∞` asymptotics.
- The multi-type role/catalysis stochastic contact family is not solved
  exactly; our stochastic contact family uses a one-type contact process as a
  declared baseline, not the full generational rule set.
- The `n=5..12` polynomial fits are exact on the verified range but not proved
  for all `n` (except the star total closed forms, whose combinatorial proof
  is left open).
- The c=1 `Θ(log n)` and c>1 exponent statements are derived via term-sum
  Laplace/Stirling analysis sketched here and numerically checked, not
  formalized in Lean.
- Fair-schedule robustness (level 4) and unbounded cumulative organization
  (level 7) are not characterized by this lane.

---

## 8. Report (≤250 words)

Lane F built an exact/symbolic statistical family study over deterministic
generational local-event worlds (path, cycle, star, complete, grid2x3) and a
contact-process family (path, cycle, star, complete). All computations are
exact integers/rationals, symbolic interpolation, or exact enumeration; no
Monte Carlo. The Stage-1 path6 calibration is reproduced exactly (L=5 80/10,
L=6 160/35; all 160 terminal, 5 all-scaffold). Every disruption-free run on n
sites terminates within n events (proof), so n=6 terminal statistics give
exact eventual probabilities. Star goal is 0 for every n and L (no 4-vertex
simple path); star totals scale as 384·C(n−1,4) and 3840·C(n−1,5); complete
counts are exact degree-5/6 polynomials. Typicality is law-dependent: path6
coincides (1/8, 7/32 across word/event/site laws), cycle6 L=6 splits
(53/156 vs 11/32), grid2x3 L=5 splits (43/260, 2123/12960, 107/648).
Resource/threshold/rule negatives: θ=3, single raw monomer inert; no catalysis
gives zero goal words; scaffold-only gives 17/1 and 25/5. Disturbance hitting
probabilities are exact rationals (h(1)=6139/23860), bracket d*∈(1/4,1/2).
For contact processes, finite chains absorb a.s.; complete-graph exact birth–
death recurrence gives E_1→−log(1−c)/c (c<1), Θ(log n) (c=1), and
(1/n)log E_1→log c−1+1/c (c>1). Exact star ladder times approach Jo's
exponent; exact path/cycle times for n≤7 establish only finite-size trends.
Key cautions: no sharp finite-n threshold; slow exponent convergence;
threshold definitions differ; finite recurrence with nucleation is not
infinite persistence.
