# E2 — Selection attribution, causal histories, and exact control-cost budgets

*Round 2, Program E (scheduler information and causal histories). Working note;
governing vision `DIRECTION.md`. Read first for this task: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`, and
`notes/spontaneous_organization/round2/{orientation,OPERATOR_DIRECTIVE}.md`. Finite
exact theory and exact small examples; no physical/quantum/gravity lift and no
novelty claim.*

## 0. Orientation record

1. **Question from `DIRECTION.md` / Round-2 orientation.** When an apparent
   organization is produced, how much of it is due to external selection
   (a scheduler/planner policy), supplied initial conditions, the fixed local
   transition rules, or structure accumulated by earlier events? Program E's
   Round-2 scope asks for exact scheduling-information measures, a correction of
   the Round-1 trace-independence defect, a distinction between causal histories
   and linearizations, and resource-constrained control-cost budgets.
2. **Alternatives and assumptions.** Apparent organization can be moved, without
   changing the final state, between (i) a favorable initial state, (ii) a
   biased/endogenous baseline law, (iii) a scheduler selecting rare enabled
   events, (iv) a rule table that forces or forbids transitions, and (v) a
   scaffold written by earlier events. We use finite deterministic event worlds
   with a declared enabled-event baseline `P_E`; all probabilities are exact
   rationals. No global clock, metric, spatial lattice, or supplied geometry is
   assumed. No endpoint probability is treated as intrinsic: every measure is
   relative to a declared reference initial law, rule, baseline, and structural
   ablation.
3. **Advance, boundary, failure.** Advance: a non-vacuous operational
   independence relation and trace-soundness lemma; an exact four-component
   attribution profile; exact binary-KL/control-budget theorem with attainability;
   deterministic-plan and trace-vs-linearization sandwiches; Doob `h`-transform
   attainability; exact small families separating initial, rule, selection and
   accumulated-structure credit. Boundary: attribution is not unique or scalar;
   one exact total can be split differently by a prior/cut; a biased baseline
   hides selection cost; probabilistic and min-plan structure credits can
   disagree; a single-use structure need not be a net bit saving. Failure:
   treating a baseline or initial split as intrinsic, conflating linearizations
   with causal histories, or reporting a scalar rarity as scheduler information.
4. **Avoiding count/checklist progress.** Theorem/probe/test counts are
   scaffolding. The substantive content is the exact operational distinction
   between sources of organization and the quantitative bounds that remain true
   across the small examples.
5. **Unresolved/redirection.** Infinite-horizon and growing-system rates,
   continuous-time/continuous-state control, Markov-policy-versus-arbitrary-
   history-policy gaps for structure-building, endogenous budgets (a scheduler
   that must pay its own KL cost), and geometry/communication lifts remain open.
   Findings redirect to resource-constrained endogenous scheduling and to
   operational ablation tests for generated structures (Programs D/F/B).

## 1. Finite event worlds and the corrected causal-history quotient

A **finite event world** is `W = (X, x0, A, En, delta)`: `X` finite states,
`x0 in X`; at each state `En(x) subset A` is the set of enabled event labels and
`delta(x,a) in X` for `a in En(x)`. A **history** is a legal word
`h = a1...aL`; `x_t = delta(x_{t-1}, a_t)`. We use terminal histories `H` (or a
declared fixed-length prefix-free set). The **uniform-enabled-event baseline**
`P_E` assigns `P_E(h) = 2^{-I(h)}` with

```
I(h) = sum_{t=1..L} log2 |En(x_{t-1})|,   b(h) = prod_t |En(x_{t-1})|.
```

Thus `I(h)` is the number of branch decisions resolved along `h`; a state with
`|En|=1` contributes zero scheduling bits.

**Corrected operational independence (fixing Round-1 B2 Definition 1.2).**
For a reachable state `x` and distinct `a,b in En(x)`, say `a,b` *commute at
`x`* iff both two-step orders are enabled and have the same endpoint
(`b in En(delta(x,a))`, `a in En(delta(x,b))`, and
`delta(delta(x,a),b) = delta(delta(x,b),a)`). This is enabledness+commutativity
as in Clarke, Grumberg, Minea and Peled (1999, p. 281). A *symmetric global*
relation `I_W` is **sound** if for every pair `(a,b) in I_W`:

- (non-vacuity) `a,b` are co-enabled at some reachable state;
- (no enabling/disabling) for every reachable state `x`:
  `a in En(x) => (b in En(delta(x,a)) <=> b in En(x))`, and symmetrically
  `b in En(x) => (a in En(delta(x,b)) <=> a in En(x))`; and
- (commutation) at every reachable state where both are enabled, `a,b` commute.

The Round-1 definition (`notes/spontaneous_organization/programs/B_scheduling_team2.md`
§1.2, Definition 1.2; blocker LH-1 in `ADVERSARIAL_REVIEW_ROUND1.md`) omitted
both the non-vacuity and the no-enabling condition: if `a` enables `b` and they
are never co-enabled, the universal co-enabled-state condition was vacuous. The
minimal one-site counterexample remains `a: 0->1`, `b: 1->2`; in the trace world
below, `(a,c)` is included by the old definition although `ac` is legal and `ca`
is not. One may also use the finer **state-indexed two-step occurrence
independence** (allow an adjacent swap at the actual prefix state whenever both
orders are defined and equal); `I_W` is the conservative global version. In all
examples both give the same classes.

**Lemma 1 (trace soundness).** If `I_W` is sound as above, then every legal word
obtained from a legal word `h` by any finite sequence of adjacent swaps of
`I_W`-pairs is legal, has the same length, event multiset, endpoint and goal
status as `h`.

*Proof.* Let `x` be the state before an adjacent `a b` in a legal word. Then
`a in En(x)` and `b in En(delta(x,a))`. If `b` were not in `En(x)`, the
no-enabling/disabling clause from `a` would give `b not in En(delta(x,a))`, a
contradiction; hence `b in En(x)` too, so both are co-enabled at `x`. Commutation
then gives both two-step orders enabled with equal endpoint. Induction on the
number of swaps preserves legality, endpoint and length; goal status is a
function of endpoint, and event multiset is unchanged. QED.

A **causal history** (trace) is an equivalence class `[h]` under these legal
adjacent swaps; its **linearizations** are the legal words in the class. A
linearization count is not a causal-history count. The three natural baselines
differ: `P_E` (uniform enabled event), `P_W` (uniform word in `H`), and `P_T`
(uniform trace class). For a trace-invariant event `Gamma` (a union of classes),
writing `q_B = P_B(Gamma)`, the exact forcing cost relative to baseline `B` is
`log2(1/q_B)`; `q_E`, `q_W`, `q_T` need not agree and `P_E` class masses need
not be uniform within a class. The trace quotient itself depends on the declared
read/write/commutation structure and is therefore representation-relative.

## 2. An exact attribution profile

A single number cannot attribute apparent organization. We define a
**four-component profile** relative to explicitly declared data: a reference
initial law `mu_ref` on a declared initial set, the rule `R=(En,delta)`, the
baseline `P_E`, a policy `pi`, a declared family of rule deletions `R^-`, and a
structural projection `kappa: X -> X` that erases accumulated coordinates to a
declared unstructured value.

**(a) Initial-condition budget.** If the actual initial law is `mu` (usually
`mu = delta_{x0}`), define

```
C_init(mu) = D_KL(mu || mu_ref)   bits in [0, infinity].
```

For a deterministic `x0`, `C_init = log2(1/mu_ref(x0))` if `mu_ref(x0)>0`, and
`+inf` if `x0` is outside the reference support (a support-level initial
prerequisite). If `x0` is already in the goal and no event occurs, organization
is *initial-static*: `C_sel=0`, `C_init` is the only nonzero component, and no
generative claim is made.

**(b) External-selection budget.** For a policy `pi` inducing law `P_pi` on `H`,
define

```
C_sel(pi) = D_KL(P_pi || P_E)   bits,
```

with the exact chain rule

```
C_sel(pi) = E_pi [ sum_t D_KL( pi_t(.|h_{<t}) || Uniform(En(x_{t-1})) ) ].
```

This is the expected per-step KL control cost of Todorov (2006, eq. (4)) in the
discrete scheduling form: `P_E` is the passive law, `pi_t` the controlled law.
If the initial state is also chosen by `mu` relative to `mu_ref`, the composed
law obeys the exact chain rule

```
D_KL(P_{mu,pi} || P_{mu_ref,E})
  = D_KL(mu || mu_ref) + E_{x~mu} D_KL(P_pi(.|x) || P_E(.|x)).
```

Thus initial and scheduler choice costs add exactly *for a declared prior*; they
are not separately canonical (Section 5).

**(c) Transition-rule attribution (support and forced steps).** Rules supply
support and enabled-set sizes. For a declared deletion `R^-` of one transition/
event, report the exact Boolean `goal_reachable(R^-)` and, when both reachable,
the change in selection information `log2(q_R/q_{R^-})`; deletion that makes the
goal unreachable is **support-necessary** and carries infinite forcing cost.
Along a history `h`, report `forced(h) = |{t: |En(x_{t-1})|=1}|` and `I(h)`. A
step with `|En|=1` costs zero selection bits and is rule-forced. For a declared
alphabet `A` (representation-relative), the exact bookkeeping identity is

```
E_pi[L] log2|A| = E_pi[ sum_t log2(|A|/|En(x_{t-1})|) ] + H(P_pi) + C_sel(pi),
```

where the first term is "rule-exclusion" bits, `H` policy randomization entropy,
and `C_sel` selection cost. Adding never-enabled labels inflates the first term
without changing organization, so this identity is bookkeeping, not an intrinsic
rule-information measure; the support-ablation profile and forced-step counts are
the primary rule measures.

**(d) Accumulated-internal-structure credit.** Let `x` be reachable from an
unstructured initial state (`kappa(x0)=x0`), with `kappa(x)=x^-` the ablated
state, `q(x)=P_E(hit G from x)`, and `c(x)=min_{hitting G from x} I(h)` (with
`+inf` if unreachable). Define:

```
support_necessary(x) : q(x)>0 and q(kappa(x))=0;
credit_prob(x) = log2( q(x) / q(kappa(x)) )       (when both q>0);
credit_plan(x) = c(kappa(x)) - c(x)               (when both finite).
```

If a legal generating history `u` from the unstructured initial state writes the
structure, its build cost is `B(u)=I(u)`. The **net single-use credit** is
`credit(x) - B(u)` (probabilistic or plan version), and if the declaration
allows `r` reuses without rebuilding, the **amortized credit** is
`r*credit(x) - B(u)`. "Accumulated" means generated by events from an
unstructured initial condition, not supplied and not merely an initial value.
All four declarations (`mu_ref`, baseline, `R^-`, `kappa`) are part of the
profile; changing any of them can change the allocation.

## 3. Exact selection bounds and control-cost budgets

Let `H` be finite prefix-free legal histories, `P_E(h)=2^{-I(h)}`, and let
`Gamma subset H` be a declared event with `q = P_E(Gamma) in (0,1)`. For a
policy law `P` on `H`, put `p = P(Gamma)`, `P_Gamma = P(.|Gamma)`,
`P_{Gamma^c} = P(.|Gamma^c)`, and `P_E,Gamma = P_E(.|Gamma)`.

**Proposition 1 (binary selection identity; budget curve).**

```
D_KL(P||P_E) = d2(p||q) + p D_KL(P_Gamma||P_E,Gamma)
                         + (1-p) D_KL(P_{Gamma^c}||P_E,Gamma^c),
```

for `0<p<1`, where
`d2(p||q) = p log2(p/q) + (1-p) log2((1-p)/(1-q))`. Consequently:

1. `D_KL(P||P_E) >= d2(p||q)`, with equality iff `P` equals `P_E` conditioned
   within `Gamma` and its complement.
2. For `p=1`: `D_KL(P||P_E) = log2(1/q) + D_KL(P||P_E,Gamma) >= log2(1/q)`,
   with equality iff `P = P_E,Gamma`.
3. For any budget `B >= 0`, the achievable organization probabilities are exactly
   `{p in [q,1] : d2(p||q) <= B}`; hence
   `p_max(B) = max{p: d2(p||q) <= B}` is the unique root of `d2(p||q)=B` in
   `[q,1]` (or `1` when `B >= log2(1/q)`). The bound is attained by
   `P_p = p P_E,Gamma + (1-p) P_E,Gamma^c`, whose KL is exactly `d2(p||q)`.
   Such a `P_p` is implementable by a history-dependent policy:
   `pi(a|h_{<t}) = P_p(h_{<=t})/P_p(h_{<t})` on positive prefixes.
4. (Control-cost reading.) `C_sel(pi)` is the expected KL control cost of
   reshaping the passive enabled-event law; `log2(1/q)` is the minimum cost of
   almost-sure forcing, and `d2(p||q)` is the minimum cost of raising success
   from `q` to `p`. The bound is relative to the declared baseline `P_E`.

*Proof.* (1) Decompose `P(h)=p P_Gamma(h)` on `Gamma` and
`(1-p)P_{Gamma^c}(h)` off `Gamma`; substituting into
`sum P log2(P/P_E)` and grouping gives the displayed identity, hence
nonnegativity. (2) Substitute `p=1` (or take the limit):
`P(h)=P_E(h)/q * (P(h)/P_E,Gamma(h))`. (3) `d2` on `[q,1]` is continuous and
strictly increasing because its derivative is
`log2(p(1-q)/(q(1-p))) > 0` for `p>q`; direct substitution into the identity
gives `D_KL(P_p||P_E)=d2(p||q)`. (4) follows from (2)-(3) and the chain rule for
`C_sel`. QED.

**Proposition 2 (deterministic plan and linearization sandwiches).** Let

```
c(Gamma) = min_{h in Gamma} I(h) = log2 min_{h in Gamma} b(h),
```

and `N_Gamma = |Gamma|` (a singleton if forcing one linearization). Then

```
log2(1/q) <= c(Gamma) <= log2(1/q) + log2 N_Gamma.
```

If `Gamma = [h]` is a trace class `tau` with linearization count `lambda(tau)`,
then `log2(1/q_tau) <= c_lin(tau) <= log2(1/q_tau) + log2 lambda(tau)`; the
difference between forcing the causal history and forcing its cheapest
linearization ("ordering information") is `log2(b_min(tau)*P_E(tau))` and lies
in `[0, log2 lambda(tau)]`. It is zero iff all linearizations have the same
branch product.

*Proof.* For `h in Gamma`, `P_E(h)=1/b(h)`, so
`b_min q = sum_{h in Gamma} b_min/b(h)`, with each summand in `(0,1]`, hence
`1 <= b_min q <= N_Gamma`. Taking `log2` gives the bounds; the trace statement
is the same with `N_Gamma = lambda(tau)`. For a trace class, `q_tau` is the sum
of `1/b(h)` over its legal linearizations. QED.

**Corollary 1 (Doob `h`-transform attains the forcing bound).** In a finite
event world with goal set `G` absorbing, let `h(x) = P_E(hit G from x)` and
suppose `q = h(x0) > 0`. Define
`pi_h(a|x) = P_E(a|x) h(delta(x,a))/h(x)` for `h(x)>0` (and
`pi_h(.|x)=P_E(.|x)` on states with `h=0`). Then `pi_h` is a nonanticipative
state policy with `P_{pi_h}(hit G)=1`, and its expected control cost to first
hit is exactly `log2(1/q)`. If `h(x0)=1`, the cost is zero; if `q=0`, the goal is
unreachable and no finite-KL policy forces it.

*Proof.* `h` is harmonic for `P_E`, so `sum_a pi_h(a|x)=1`. For a finite path
up to the hitting time `tau`,
`prod_{t<=tau} pi_h(a_t|x_{t-1}) / prod P_E(a_t|x_{t-1}) = h(X_tau)/h(x0)`.
Since `h=1` on `G` and the non-goal bottom classes have `h=0` (else their
positive `h` would contradict `P_E(hit G)`), the `pi_h` chain cannot enter a
non-goal bottom class and hits `G` a.s. Thus the likelihood ratio is the constant
`1/q` on the hitting event, and the expected log-likelihood ratio is
`log2(1/q)`. This is the finite-state Doob `h`-transform conditioning identity
(Levin, Peres and Wilmer, 2017, §17.6.1, pp. 255-256). QED.

**Corollary 2 (KL budget curve is the binary contraction).** If a policy is
constrained to cost at most `B` bits, its success probability cannot exceed the
unique `p_max(B)` with `d2(p_max||q)=B`, and this is attained by the
history-dependent law `P_p` in Proposition 1(3). In the absorbing-goal case the
endpoint `p=1` is exactly the Doob policy of Corollary 1; in general the
history-dependent construction of Proposition 1(3) attains the curve. This is
the exact binary-event rate-distortion/control-budget curve; the full continuum
of achievable `(C_sel,p)` pairs is `(d2(p||q),p)` for `p in [q,1]` together with
dominated points above it. No claim of novelty is made for the underlying
KL/data-processing identity.

**Resource-constrained endogenous scheduling (open interface).** If the
scheduler is itself a subsystem of the world and its choices must be paid from
a finite declared control budget `B` (bits), Corollary 2 bounds its achievable
organization probability by `p_max(B)`; spending the budget is itself a
resource use, not a free by-product. Our attribution profile treats `pi` as
external; an endogenous treatment must also account for the cost of realizing
and maintaining `pi` in the rule/structure components. The exact accounting of
this feedback is left open here.

## 4. Exact small worlds (all values exact rationals; logs are display)

The executable file `attribution.py` certifies every assertion below with
`Fraction` arithmetic. All terminal goals are absorbing; all worlds are
deterministic local-event worlds. The code's only floats are `*_bits` display
fields.

### 4.1 Choice world: selection and multiplicity

`R`: one `build` event -> `S` and `m-1` poison events -> dead `Z`; `S`: `g` goal
events -> `G`. Thus `q_E = 1/m`, `q_W = g/(g+m-1)`, `b_min = m*g`,
`N_G = g`.

- `m=2, g=2`: `q=1/2`, `I_sel = log2 2 = 1` bit; goal histories `build c1` and
  `build c2` each `1/4`; `b_min=4`, `c=2` bits, `N_G=2`, and
  `b_min*q = 2 = N_G` (upper sandwich tight). A deterministic plan
  `build c1` has `D_KL = 2 = 1 + 1`: one bit pays rarity, one bit pays choosing
  among goal histories. The minimum-KL forcing policy `P_E(.|G)` has cost
  exactly `1` bit and randomizes `c1,c2` uniformly; the Doob policy agrees. At
  budget `B=log2(6/5) ~ 0.263`, exact comparison gives
  `d2(3/4||1/2) ~ 0.1887 < B < d2(4/5||1/2) ~ 0.2781`, so
  `p_max(B) in (3/4,4/5)`; at `B=1` bit, `p_max=1`.
- `m=3, g=1`: `q=1/3`, `I_sel = log2 3`, `N_G=1`, `b_min=3`, `c=log2 3`, and
  `b_min*q = 1` (lower sandwich tight). A unique goal history makes rarity and
  deterministic plan cost coincide.

### 4.2 Trace world: causal history vs linearization and baseline relativity

Two sites `(s1,s2)`; `a` sets `s1 0->1`, `b` sets `s2 0->1`, `c` is enabled only
when `(s1,s2)=(1,0)` and sets `s2->1`. Legal length-2 terminal histories:
`ab` (`P_E=1/4`), `ba` (`1/2`), `ac` (`1/4`), all endpoint `(1,1)`.

- Corrected `I_W = {(a,b)}`; the old vacuous definition adds `(a,c)` because
  `a` and `c` are never co-enabled, and would license the illegal representative
  `ca` (`ac` legal, `ca` not). State-indexed occurrence classes agree:
  `tau_ab = {ab, ba}`, `tau_ac = {ac}`.
- Baseline masses of `tau_ab`: `P_E=3/4`, `P_W=2/3`, `P_T=1/2`; for `tau_ac`:
  `P_E=1/4`, `P_W=1/3`, `P_T=1/2`. The same causal-history event therefore costs
  `log2(4/3)=0.415` bits to force relative to `P_E`,
  `log2(3/2)=0.585` bits relative to `P_W`, and `1` bit relative to `P_T`.
- `b_min(tau_ab)=2` (`ba`), `lambda(tau_ab)=2`, `b_min*P_E=3/2`; forcing the
  cheapest linearization costs `1` bit while forcing the causal history costs
  `0.415` bits, an ordering excess of `log2(3/2)=0.585` bits. Single word costs:
  `ab=2`, `ba=1`, `ac=2` bits. The variation of `I(h)` inside one trace class
  (`1/4` vs `1/2` word probability) is exactly why `P_E` is not trace-uniform.

### 4.3 Rule-forced vs selection-required organization

- Forced chain `x0 -> ... -> x_L` (`L=4`, one enabled event at each step):
  `q=1`, `I_sel=0`, `b_min=1`, `c=0`, one history; the rule forces organization
  with zero scheduling bits. Deleting the last rule transition makes the goal
  unreachable.
- Branching chain (`L=4`, two enabled events at each step: one good, one poison):
  `q=1/16`, `I_sel=4` bits, `b_min=16`, `c=4`, `N_G=1`; every step is a
  selection bit. Both worlds have the same number of rule steps; the difference
  is branch multiplicity supplied by the rule table and paid by the scheduler.

### 4.4 Accumulated internal structure and ablation credit

World: at raw `R`, `build->S` and `direct->D1` (two branches); at `S`, forced
`grow->G`; at `D1` and `D2`, two branches each (good continues, bad -> `Z`).
Undamaged `R`: `q=5/8`, `I_sel=log2(8/5)~0.678` bits, `N_G=2` (goal histories
`build grow` with `1/2`, `direct good1 good2` with `1/8`), `b_min=2`, `c=1`.
`S` is goal-forced: `q=1`, `c=0`.

- **Damage ablation:** disable `build` at `R`. Only the direct path remains:
  `q=1/4`, `I_sel=2`, `c=2`. Structure credit `credit_prob = log2(4)=2` bits
  (equals `credit_plan=2`); build cost from undamaged `R` to `S` is
  `B=log2 2=1` bit; net single-use credit `= +1` bit
  (`factor 4/2=2`). Support-necessary when both `build` and `direct` are
  disabled (goal unreachable).
- **Undamaged rebuild comparison:** from `R`, `credit_prob=log2(8/5)~0.678`
  bits, net `= 0.678-1 = -0.322` bits; `credit_plan = c(R)-c(S) = 1-0 = 1` bit,
  net plan `=0`. The probabilistic and min-plan credits disagree (a direct
  fallback changes `q` but not the cheapest plan). Thus structure credit is
  intervention- and credit-definition-relative, and a single-use structure is
  not automatically a net bit saving; amortized credit over `r` reuses would be
  `r*credit - B`.

### 4.5 Cyclic world: Doob policy and infinite-history boundary

`R` has `loop->R`, `build->S`, `poison->Z`; `S` has forced `c->G`. Hitting
probability `h(R)= (1/3)h(R)+(1/3)*1+(1/3)*0` gives `h(R)=1/2`;
`h(S)=1`, `q=1/2`. The Doob policy is `pi_h(loop|R)=1/3`,
`pi_h(build|R)=2/3`, `pi_h(poison|R)=0`, `pi_h(c|S)=1`. Expected visits to `R`
are `3/2`; per-step KL at `R` is `(2/3)log2 2 +(1/3)log2 1 = 2/3` bits; total is
`(3/2)(2/3)=1` bit `= log2(1/q)`. The shortest deterministic plan `build c` has
branch product `3` (`1.585` bits), strictly above `I_sel=1`; the goal has
infinitely many histories (any number of loops), so `N_G` is infinite and the
finite sandwich upper bound does not apply. This is an exact finite-state
infinite-history boundary.

### 4.6 Prior shift and baseline hiding (non-uniqueness)

Using choice world `m=2,g=1`: `q_R=1/2`, `q_S=1`.

- With the declared initial set `{R,S}` and reference prior
  `mu_ref(R)=2/3, mu_ref(S)=1/3`: starting at `S` costs
  `C_init=log2 3` bits and `C_sel=0`; starting at `R` costs
  `C_init=log2(3/2)` and `C_sel=log2 2`, so
  `log2(3) = log2(3/2)+log2(2)` exactly (`factor 3 = (3/2)*2`). The same total
  is split differently by the declared cut. With uniform prior `(1/2,1/2)`, the
  factors are `2` (start `S`) versus `4` (start `R`); equal totals therefore
  depend on the declared prior and are not an invariant of the trajectory.
- Biased full-support baseline `Q(build|R)=3/4`, `Q(poison|R)=1/4`: `q_Q=3/4`,
  so forcing costs `log2(4/3)~0.415` bits instead of `1` bit under `P_E`. A
  deterministic `Q(build)=1` would give `q_Q=1`, `I_sel=0` while the poison
  event remains enabled and can fail: scheduler bias is then hidden inside the
  declared baseline. No baseline-free "scheduler information" exists (this
  restates the Round-1 SS-1 correction in `ADVERSARIAL_REVIEW_ROUND1.md` §1.4).

## 5. Non-uniqueness, prior art, and scope limits

**Proposition 3 (attribution is declared-relative).** Given the same world, goal
event and endpoint organization, the profile of Section 2 is not determined by
the world or trajectory alone: (i) the initial/selection split changes with
`mu_ref` and with the declared cut point via the exact KL chain rule (example
4.6); (ii) selection bits change with the declared baseline (`P_E`, biased `Q`,
`P_W`, `P_T`; examples 4.2, 4.6); (iii) rule attribution is a support/ablation
profile, and deleting an event changes both the baseline enabled set and `q`;
(iv) structure credit changes with the ablation map and with the credit notion
(probabilistic vs min-plan; example 4.4). Consequently a scalar "fraction of
organization due to X" is not an invariant of the world.

*Proof.* The chain rule in Section 2 gives (i) directly; the remaining items are
exhibited by the exact examples above. QED.

**Prior art read (primary sources; no novelty claim).**

- **KL control and Doob conditioning.** Todorov (2006, NIPS 19, pp. 1369-1376)
  defines control cost as KL between controlled and uncontrolled transition rows
  (eq. (4)), with optimal controlled transitions proportional to passive
  probabilities times exponentiated value (eq. (14)). Levin, Peres and Wilmer
  (2017, *Markov Chains and Mixing Times*, 2nd ed., AMS, §17.6.1, pp. 255-256)
  define the Doob `h`-transform `P^h(x,y)=P(x,y)h(y)/h(x)` and prove it is the
  chain conditioned to hit a target; this is our Corollary 1. Chétrite and
  Touchette (2015, *J. Stat. Mech.* P12001, DOI 10.1088/1742-5468/2015/12/P12001,
  arXiv:1506.05291, abstract and §§I-II) identify the driven process as a
  generalized Doob transform with relative-entropy variational and optimal-
  control representations. Kappen (2005, *J. Stat. Mech.* P11011,
  arXiv:physics/0505066, abstract) supplies the path-integral/linearized-HJB
  tradition. These are the lineage of our control-cost reading; the binary KL
  decomposition and budget curve are proved directly in Proposition 1.
- **Bounded rationality/rate-distortion.** Genewein, Leibfried, Grau-Moya and
  Braun (2015, *Frontiers in Robotics and AI* 2:27,
  DOI 10.3389/frobt.2015.00027, §2.1-2.2) formulate bounded decision-making as
  expected utility minus a KL transformation cost, and connect it to
  rate-distortion. Our `p_max(B)` curve is the binary-event specialization of
  that same constrained-cost logic (not an equivalence to their multi-state
  formulation).
- **Interventional and multivariate attribution.** Ay and Polani (2008,
  *Advances in Complex Systems* 11(1):17-41, DOI 10.1142/S0219525908001465,
  §5) define information flow by interventional (post-`do`) kernels rather than
  observational mutual information; this supports our use of ablation/prior
  shifts rather than raw correlations. Fitelson and Hitchcock (2011, in
  *Causality in the Sciences*, OUP, pp. 600-627) survey multiple probabilistic
  causal-strength measures and explicitly argue for pluralism; they show
  different measures quantify different aspects rather than one canonical
  strength. Williams and Beer (2010, arXiv:1004.2515, pp. 1-5) show that
  multivariate information decomposition is not generally accepted and that
  partial information is not symmetric even in simple cases. Neither machinery
  is imported as an ontology; both motivate reporting a profile rather than a
  single attribution scalar.
- **Structure versus residual.** Vereshchagin and Vitányi (2004, *IEEE Trans.
  Information Theory* 50(12):3265-3290, DOI 10.1109/TIT.2004.838346, §§I-II)
  formalize Kolmogorov's structure function and two-part model/residual
  description. We use the conceptual distinction (regular structure versus
  accidental detail) only; our measures are finite probabilistic KL/ablation
  quantities, not algorithmic complexity claims.
- **Concurrency and traces.** Clarke, Grumberg, Minea and Peled (1999, *STTT*
  2:279-287, p. 281) define independence by enabledness and commutativity; they
  note that their definition allows independent transitions to enable one
  another. Our corrected `I_W` adds non-vacuity of co-enablement and
  no-enabling/disabling stability, which is what makes a global trace congruence
  sound for arbitrary legal words. The Round-1 B2 Definition 1.2 vacuity blocker
  is repaired by these additions; the trace world in §4.2 reproduces the failure
  of the omitted conditions.

**Limits.** All results are finite-state, finite-alphabet, deterministic-rule
event worlds with terminal/absorbing goals; compactness of arbitrary history
spaces, infinite-state survival, continuous-time holding times, and endogenous
schedulers whose control budget is itself consumed by world dynamics are not
treated here. `P_E` is a declared modeling baseline, not derived from
clocklessness; `mu_ref` and `kappa` are declared references. The trace quotient
is representation-relative. No physical, quantum, gravitational, agency, or
evolutionary-selection claim is made.

## 6. Verification

`experiments/spontaneous_organization/round2/e_scheduler_information/attribution.py`
is self-contained (stdlib only, exact `Fraction` arithmetic; `python3 -B`) and
runs all exact checks and prints a JSON summary. It asserts: trace soundness and
the old vacuous-pair failure; exact class weights; the binary-KL comparisons
`d2(3/4||1/2) < log2(6/5) < d2(4/5||1/2)` and `d2(1||1/2)=log2 2`;
`b_min*q` sandwich values; Doob policies and absorption; the structure net
credit factors (`4/2=2`, `(8/5)/2=4/5`); and the prior identity
`(3/2)*2=3`. The note and this code are the only artifacts written.
