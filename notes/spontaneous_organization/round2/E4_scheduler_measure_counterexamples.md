# E4 — Adversarial scheduler-measure counterexamples and Round-1 B corrections

*Round 2, Program E (scheduler information and causal histories), E4.
Working note; governing vision [`DIRECTION.md`](../../../DIRECTION.md).
Finite exact theory / adversarial verification only; no discovery claim, no
physical/quantum/gravity lift, no novelty claim.*

Artifacts: this note and
`experiments/spontaneous_organization/round2/e_scheduler_information/scheduler_checks.py`
(read-only, standard library only, exact `fractions.Fraction`, writes no
files). The committed Round-1 B lane
(`experiments/spontaneous_organization/lanes/b_scheduling/`) is read-only and
never edited. Exact commands/results are in §8.

## 0. Orientation record (AGENTS.md §"Required orientation")

1. **Conceptual question from `DIRECTION.md` / Round-2 orientation.** An
   apparent organization can be produced by external scheduler selection,
   supplied initial conditions, a fixed rule table, the chosen probability
   baseline, or accumulated internal structure. Program E asks for an exact
   scheduler-information account of what is necessary, what is baseline- and
   representation-relative, and where causal histories differ from their
   linearizations. This note attacks the load-bearing inequalities and the
   Round-1 B claims by exact counterexample: arbitrary-baseline `q_min`,
   binary `d_2`/KL bounds and equality conditions, linearization vs causal
   history counts, and fair schedule classes.
2. **Alternatives and assumptions.** Apparent bounds can fail through a
   restricted policy class, a zero-mass support boundary, a trace-level law
   lifted ambiguously to histories, or a measure-zero fair counterexample. We
   use finite prefix-free/fixed-length event histories, exact rational laws,
   declared enabled/disabled actions and declared fairness granularities. No
   global clock, metric, spatial lattice or supplied geometry is assumed; path6
   and cycle6 are Stage-1 calibration instruments only.
3. **Advance, boundary, failure.** The exact content is a set of sharp
   boundary/failure witnesses and a correction list: (i) the KL/`d_2` bound is
   sound but its equality/infimum is over *unrestricted history-dependent*
   policies and can be strictly unattained in state-only classes; (ii) the
   arbitrary-baseline `q_min` bound needs support/positive-infimum
   qualifications; (iii) trace-uniform `P_T` is a law on *traces*, so its
   history-level `c_0, N_eff` are lift-dependent and the Round-1 plan's
   `T1(k)` "rarity-dominated under `P_T`" row is wrong; (iv) Gouda closure is
   sufficient, not necessary for GF-robust targets, and "level 4 does not imply
   level 3" has the implication direction wrong in the finite full-support
   regime; (v) measure-theoretic KL bounds cannot certify universal
   fair-schedule robustness against a measure-zero fair failure, while a
   positive-measure fair trap is visible to `I_sel`. Failure would be a
   counterexample to the actual KL/`d_2` inequality, the trace-soundness
   diamond, or the finite SCC criterion; none was found.
4. **Avoiding count/checklist progress.** The 104 script checks and 16 B-lane
   pytest checks are verification scaffolding, not progress measures. The
   conceptual output is the boundary/lift/fairness-quantifier distinction and
   the record of which Round-1 implications remain sound.
5. **Unresolved and redirection.** Infinite-horizon/per-step KL and measure-zero
   fair failures, local implementability of trace-uniform or history-dependent
   policies under endogenous budgets, nonlinear/multi-dimensional scheduler
   resources, and finite-to-infinite fairness/absorption transfer remain open.
   Findings redirect E1–E3 to state the outcome space (trace vs word) of every
   `P_T`/`c_0` claim and to classify a fair failure by baseline measure and
   fairness granularity.

## 1. Exact setup and labels

Let `H` be a finite prefix-free set of legal histories (terminal or
fixed-length), `P_E(w)=2^{-I(w)}` with `I(w)=Σ_t log2 |En(x_{t-1})|` the
uniform-enabled-event law, `P_W` uniform on `H` (the stopping convention is
part of the law), and `P_T` uniform on the trace quotient `T=H/≡_I`. A
**history-level lift** of `P_T` additionally specifies the law within each
trace class: uniform-within-trace gives
`P_T(w)=1/(|T|·λ(τ(w)))`; a class-atomic lift puts the entire class mass
`1/|T|` on one representative. `P_T(Γ)` is well-defined for trace-invariant
`Γ` without a lift, but `P_T(w)`, `c_0`, and `N_eff` are **not**.

For a goal event `Γ⊆H`, write `q=P_E(Γ)`, `p=P(Γ)`, and

```
d_2(p||q) = p log2(p/q) + (1-p) log2((1-p)/(1-q))
```

with the extended-real conventions: `d_2(0||q)=log2(1/(1-q))` for `q<1`,
`d_2(1||q)=log2(1/q)` for `q>0`, and `+∞` when `q=0<p` or `q=1>p`. For a
history law `P0` on discrete `H` with `p0=P0(Γ)>0`,

```
c_0(Γ;P0) = min_{w∈Γ} -log2 P0(w),   N_eff = p0 / max_{w∈Γ} P0(w),
c_0 = log2(1/p0) + log2 N_eff,       1 ≤ N_eff ≤ N_Γ=|Γ|.
```

For `P0=P_E`, `-log2 P_E(w)=I(w)=log2 b(w)` and `N_eff=b_min·p0`, recovering
the B1 sandwich `log2(1/p0) ≤ c_0 ≤ log2(1/p0)+log2 N_Γ`. For `P_T` the same
identity applies only **after** a history-level lift is declared, and then
`N_eff` depends on the lift.

Fairness is run-level unless explicitly stated:

- **GF (Gouda transition strong fairness):** for every state transition
  `(s,s')`, if `s` occurs infinitely often then `(s,s')` occurs infinitely
  often (Gouda 2001, p. 120).
- **Event-strong fairness:** every event label enabled infinitely often fires
  infinitely often. **Event-weak fairness:** every event label continuously
  enabled from some point fires infinitely often. **Site fairness:** every
  declared site is selected arbitrarily late.
- **Finite-run convention:** a finite maximal run is fair or not by explicit
  declaration (Gouda's model assumes at least one enabled action at every
  state and uses infinite computations, p. 115; Round-1 B2 records Francez
  1986 p. 46 declaring finite paths fair, [via B2]).

All load-bearing numbers below are exact rationals/integers; decimal logs are
marked `approx`.

## 2. KL/`d_2` bound: exact verification, equality, and policy-class gap

### 2.1 Sound bound and exact certificates

For any finite law `P0` on `H`, any `P≪P0` and any event `Γ` with
`p=P(Γ), q=P0(Γ)` (when the conditionals are defined; boundary `p,q∈{0,1}`
uses the extended conventions above):

```
D_KL(P||P0) - d_2(p||q)
  = p D_KL(P(.|Γ)||P0(.|Γ)) + (1-p) D_KL(P(.|Γ^c)||P0(.|Γ^c)).
```

Thus `D_KL(P||P0) ≥ d_2(p||q)`, with equality iff the two conditional laws agree
where their weights are positive (for `p=1` only the `Γ` conditional matters;
for `p=0` only `Γ^c`). This is the binary data-processing inequality: chain rule
(Polyanskiy–Wu, Theorem 2.13, p. 28) and KL DPI/Corollary 2.17 (Theorem 2.15,
p. 31). The `p=1` special case gives
`D_KL(P||P0) = log2(1/q) + D_KL(P||P0(.|Γ)) ≥ log2(1/q)`, equality iff
`P=P0(.|Γ)`. The right side uses the **baseline** `q`, not the policy success
`p=1`.

Exact script witnesses (H = 4 histories, `P0` uniform `1/4`, `Γ={h0,h1}` unless
noted; all values `Fraction`):

| id | law `P` | `p,q` | exact result |
|---|---|---|---|
| A1 | `P=P0` | `1/2,1/2` | `D_KL=0=d_2`; equality |
| A2 | `P=P0(.|Γ)` (`1/2,1/2,0,0`) | `1,1/2` | `D_KL=1` bit `=log2(1/q)`; equality |
| A3 | `(1/2,0,1/4,1/4)` | `1/2,1/2` | `D_KL=1/2` bit `> d_2=0`; conditionals on `Γ` differ |
| A4 | `(3/8,3/8,1/8,1/8)` | `3/4,1/2` | conditional laws equal; `D_KL=d_2=(3/4)log2(3/2)-1/4` (`approx 0.18872` bits) |
| A5 | `(1/2,1/4,1/8,1/8)` | `3/4,1/2` | `D_KL=1/4` bit; exact `d_2<1/4` since `(3/2)^3(1/2)=27/16<2` in the rational-power certificate |
| A6 | `P_σ*`: `ac:1/2, be:1/2` on `{ac,ad,be,bf}`, `Γ={ac,ad}` | `1/2,1/2` | `D_KL=1` bit, `P_σ*(Γ)=1/2<1`; `d_2=0`; exact B2 Remark 3.4 non-a.s. witness |
| A7 | `(3/4,1/4,0,0)` | `1,1/2` | supported on `Γ` but `P(.|Γ)≠P0(.|Γ)`; `D_KL=log2(2)+D_KL(P||P0(.|Γ))>1` bit |

A6 shows why a positive `I_sel=log2(1/q)` minimum, or a finite-KL a.s.-organizing
policy, is not equivalent to baseline a.s. success: the policy `σ*` has success
`1/2` and pays `1` bit, while the baseline pays `0` at `p=q=1/2`. Round-1 B2
Remark 3.4 and the Round-1 corrections are therefore sound.

### 2.2 Attainment is policy-class relative

The equality case `P=P0(.|Γ)` is a valid **unrestricted history-dependent**
causal kernel (the Doob `h`-transform when `Γ` is a state/endpoint event; E2
Corollary 1; Levin–Peres–Wilmer §17.6.1, pp. 255–256, recorded in E2). It need
not be a state-only or time-homogeneous scheduler.

Exact witness A8: one state; two enabled events `a,b`; fixed horizon `L=3`;
`P0=P_E` uniform on the 8 words `{a,b}^3`; `Γ =` words containing at least one
`a`; `p0=7/8`, so `I_sel=log2(8/7)` bits (`approx 0.192645`, and exactly
`0<log2(8/7)<1` because `1<8/7<2`).

* The unrestricted history-dependent policy `P0(.|Γ)` is `1/7` on each of the
  7 goal words, `0` on `bbb`; its KL is `log2(8/7)` bits (all seven goal words
  have likelihood ratio `(1/7)/(1/8)=8/7`).
* A **time-homogeneous state-only** policy chooses `a` with fixed `r` each
  step. `P(Γ)=1` forces `r=1` (else `bbb` has positive probability), giving
  `P=δ_{aaa}` and `D_KL=log2(8)=3` bits — strictly above `log2(8/7)` by
  `log2 7` bits (`approx 2.807`).
* A **time-indexed state-only** policy has per-step probabilities
  `(r_1,r_2,r_3)`. `P(Γ)=1` requires some `r_i=1`; its support is then a
  four-point rectangle, never the 7-point conditional law. Entropy is at most
  2 bits on the remaining two free steps, so `D_KL = 3 − H ≥ 1` bit; attained
  at `(1,1/2,1/2)` with `D_KL=1` bit, again above `log2(8/7)` by
  `log2(7/4)` bits (`approx 0.807`). Only a history-dependent hit flag attains
  the bound.

**Correction/qualification.** Round-1 B1 REPORT Theorem 1 item 5 and claims
B1-C5 ("equality at `P_UE(.|G)`"; "exact information cost") are correct over
all history laws, but must be read with "unrestricted history-dependent policy
class"; over state-only/time-homogeneous/time-indexed classes the infimum can be
strictly larger (implementation overhead). Round-1 B2 Lemma 3.3 already defines
policies as history-dependent kernels and E2 Proposition 1(3) notes the
history-dependent implementability, so their statements are not refuted; the
qualification is needed wherever "scheduler" is assumed local/Markov.

Also: B1-C5's `E_P[I] ≥ log2(1/p)+H(P)` is stated after "any scheduler `P`
supported on `Γ`" (equivalent to `q=1`); for general `q=P(Γ)` the exact statement
is `E_P[I] = D_KL(P||P_UE)+H(P) ≥ d_2(q||p)+H(P)`, not `log2(1/p)+H(P)` unless
`q=1` (REPORT Theorem 1 item 3 scopes `q=1`; make B1-C5 wording explicit).
The equality condition also requires `p>0` and `P≪P_UE`.

## 3. Arbitrary baselines and `q_min`

For a baseline `P` assigning positive probability to every enabled event at
every reachable legal prefix, define
`q_min(P) = min/inf_{reachable h, enabled e} P(e|h_<t)`. For any legal history
`h` of length `L` in `supp(P)`,

```
C_KL(δ_h; P) = -log2 P(h) = Σ_t -log2 P(e_t|h_<t) ≤ L log2(1/q_min(P)).
```

For `P_E` on a finite world, `q_min(P_E)=1/M` where
`M=max_{reachable x, En(x)≠∅} |En(x)|`; the exact `P_E` bound is `L log2 M`
and the `L log2|A|` bound is valid only for baselines with per-step probability
at least `1/|A|` (or `P_E` with `M≤|A|`).

Exact script witnesses:

* **B1 (old uniform bound fails).** `A={a,b}`, `Q(a)=1/4,Q(b)=3/4`,
  `q_min=1/4`. Forcing `a` costs `-log2 Q(a)=2` bits `> log2|A|=1` bit;
  `2=L log2(1/q_min)` is tight. Forcing `b` costs `log2(4/3)` (`approx 0.415`)
  `<1` bit because `3/4>1/2`. This verifies B2 Remark 3.3a's correction of
  the Round-1 `L log2|A|` claim.
* **B2 (zero-mass boundary; correction to B2 Remark 3.3a item 1).** Let
  `Q(a)=0,Q(b)=1/4,Q(c)=3/4`. If `q_min` is `min_{a:Q(a)>0}Q(a)=1/4` (as
  written for the one-step specialization), the claimed
  `-log2 Q(a) ≤ log2(1/q_min)` reads `+∞ ≤ 2` and is false. Forcing `a`
  has infinite KL because `a` lies outside the support. Correct statement:
  restrict to `h∈supp(P)` (or require `Q(a)>0`), or define `q_min` over *all*
  enabled events; then `q_min=0` and both sides are extended-infinite. B2's
  prose "forcing a zero-probability event requires infinite KL" has the right
  content, but item 1's inequality needs this support qualifier.
* **B3 (`P_E` specialization and tightness).** World with state `0` enabling
  `g,x,y` and transitions `g→goal` (terminal), `x,y→0`; `M=3`, `q_min=1/3`.
  The legal word `x^L` has `P_E=3^{-L}`, so `-log2 P_E = L log2 3 =
  L log2(1/q_min)` exactly for `L=1,2,3`; the bound is attained.
* **B4 (horizon-dependent `q_min→0`; positive-infimum assumption essential).**
  One state, events `a,b`, horizon `L`; at prefix length `t`,
  `P(a|h)=2^{-(t+1)}`, `P(b|h)=1-2^{-(t+1)}`. Then `q_min(L)=2^{-L}` and the
  worst word `a^L` has probability `2^{-L(L+1)/2}` (exact dyadic). For
  `L=1,2,3,4` the exact costs are `1,3,6,10` bits, bounded by
  `L log2(1/q_min)=L^2 = 1,4,9,16`; all 2^L word probabilities were computed
  exactly and every factor is `≥q_min(L)`. As `L→∞`, `q_min→0` and
  `L log2(1/q_min)=L^2` diverges, so there is no horizon-uniform finite bound
  without the positive-infimum assumption. `q_min` is a kernel/horizon property,
  not an intrinsic baseline invariant.

## 4. Linearization vs causal-history counts

### 4.1 Exact `T1(k)` family and the trace-lift correction

`T1(k)`: `k` pairwise independent required events `a_1,...,a_k` plus a poison
`c` that disables all remaining `a_i` and terminates. Complete goal words are
the `k!` permutations of all `a_i` (one trace, `λ=k!`); complete failure words
are `k! Σ_{i=1}^k 1/i!` words in `2^k−1` failure traces
`S∪{c}` with linearization count `λ=|S|!`. Thus `|H|=k!Σ_{i=0}^k 1/i!`, `|T|=2^k`,
`P_E(goal)=1/(k+1)`, and (with the uniform-within-trace lift)
`P_T(goal)=2^{-k}`, `P_W(goal)=k!/|H|`.

Exact computation for `k=2..6` (all arithmetic exact; `c_0` logs are symbolic
`log2` of integers, decimals are `approx`):

| k | words | traces | `P_W` | `P_T` | `P_E` | `N_eff` under `P_W`, `P_E`, uniform-lift `P_T` | `c_0(P_T)` bits | `c_0(P_E)` bits |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 5 | 4 | 2/5 | 1/4 | 1/3 | 2, 2, 2 | `log2 8 = 3` | `log2 6 ≈ 2.585` |
| 3 | 16 | 8 | 3/8 | 1/8 | 1/4 | 6, 6, 6 | `log2 48 ≈ 5.585` | `log2 24 ≈ 4.585` |
| 4 | 65 | 16 | 24/65 | 1/16 | 1/5 | 24, 24, 24 | `log2 384 ≈ 8.585` | `log2 120 ≈ 6.907` |
| 5 | 326 | 32 | 60/163 | 1/32 | 1/6 | 120, 120, 120 | `log2 3840 ≈ 11.907` | `log2 720 ≈ 9.492` |
| 6 | 1957 | 64 | 720/1957 | 1/64 | 1/7 | 720, 720, 720 | `log2 46080 ≈ 15.492` | `log2 5040 ≈ 12.299` |

The load-bearing exact checks are: `|T|=2^k`, `|H|=k!Σ 1/i!`, the three
`P_B(goal)` fractions, every goal word having equal probability under each law,
and `N_eff=k!` exactly under `P_W`, `P_E`, and the uniform-within-trace lift of
`P_T`. For `P_T` under the **class-atomic lift** (one representative per trace,
entire class mass on it), the same trace-level `P_T(goal)=2^{-k}` holds, but
`N_eff=1` and `c_0=k`. Thus `P_T` on traces alone does not determine history-level
`c_0,N_eff`; the within-trace lift is an additional baseline choice.

**Correction (Round-1 next-cycle plan `T5` and `E5`).** The plan states:
"under `P_T`, `p=2^{-k}`, `c=k`, `N_eff=1` (rarity-dominated); under `P_E`,
`p=1/(k+1)`, `c=log2((k+1)!)`, `N_eff=k!` (multiplicity-dominated)". The `P_T`
row mixes a **trace-level** probability/plan (`c=k`, `N_eff=1`) with the
history-level `c_0,N_eff` definitions. Under the natural uniform-within-trace
lift, `T1(k)` has
`p=2^{-k}`, `c_0=k+log2(k!)`, `N_eff=k!`, so
`c_0/log2(1/p)=1+log2(k!)/k→∞` — multiplicity-dominated, not
rarity-dominated. The `c=k,N_eff=1` numbers hold only for a plan whose outcome
is a trace (or for the class-atomic lift), not for a history plan. The three
word-level laws `P_W,P_E,P_T(uniform lift)` all have `N_eff=k!` here because
the goal event is a single trace with `k!` equiprobable linearizations. Only
`R(L)` (one goal word; `N_eff=1` under `P_E`, and `P_W=P_T` with one goal word)
is rarity-dominated. Correct the plan's regime table and the E5 expectation
accordingly. This does not affect E2 Proposition 2 (which treats a trace class
and `P_E` with `N_Γ=λ(τ)` explicitly) or the sound class-level comparisons in
Round-1 B1.

### 4.2 Other exact trace/linearization checks

* `N_eff` is a real effective weight, not an integer count. General-baseline
  example: `H={h1,h2,h3}`, `Γ={h1,h2}`, `P0=(1/2,1/4,1/4)`: `p0=3/4`,
  `max_{w∈Γ}P0=1/2`, `c_0=1` bit, `N_eff=3/2`; exact identity
  `1=log2(4/3)+log2(3/2)` and `log2(4/3)≤1≤log2(4/3)+log2 2`. The script's
  `A1–A8` and `T1(k)` checks use this identity exactly.
* `M`-bound: `P_T(Γ)/M ≤ P_W(Γ) ≤ M P_T(Γ)` with `M=k!` is verified exactly
  for `k=2..6` (e.g. `k=5`: `P_T/M=1/3840`, `P_W=60/163`, `M P_T=120/32=15/4`).
* **SB0 vacuity regression:** on the one-site world `a:0→1`, `b:1→2`, no state
  enables both `a,b`; the old global "commute at every co-enabled state"
  relation is vacuous while `ab` is legal and `ba` is illegal. This confirms
  the Round-2 protocol/E2 non-vacuity fix to Round-1 B2 Definition 1.2. The
  Round-1 B1 lane uses declared read/write footprint independence and verified
  all swaps legal/endpoint-preserving on its worlds; those class counts remain
  valid for the declared footprint, but are representation-relative (changing
  read sets changes the quotient).
* **Read-only Round-1 B lane data cross-checks** (`data/results.json` SHA-256
  `d0d01482...`): path6 L5 `10/80` goal, 32 classes (16×1, 16×4), class masses
  `1/256`/`15/256` (`P_UE`), `1/80`/`1/20` (`P_UH`), `1/32` (`P_UC`); path6 L6
  32 classes all size 5, all `P_UE` class mass `1/32`, products
  `[64,128,256,512,512]`; cycle6 L5 80 classes (32×1,32×4,16×6), all products
  256, `P_UC=9/80` vs `P_UE=13/128`; cycle6 L6 184 classes (64×1,80×4,40×6) vs
  32 endpoints, `P_UE=11/32`, `P_UH=53/156`, `P_UC=63/184`;
  word TV(`P_UE`,`P_UH`)=`7/20` (path L5/L6), `21/208` (cycle L6). Path6/cycle6
  terminal sandwiches: path `p=7/32, N_G=35, b_min=64, c=6, b_min·p=14`;
  cycle `p=11/32, N_G=212, b_min=512, c=9, b_min·p=176`. All match the
  committed B lane and pass its 16 tests; no adversarial discrepancy found.

## 5. Fair schedule classes: exact boundaries and corrections

### 5.1 Exact finite trichotomy (run-level GF)

For a finite transition graph `W=(X,→)` and target `O⊆X`, a run-level GF-fair
maximal run's set of recurring states is a bottom SCC (strongly connected and
closed under all outgoing transitions), and every reachable bottom SCC admits
a GF-fair closed-walk enumeration. Hence, with an explicit finite-run
convention:

1. every GF-fair run **visits `O` at least once** iff no bottom SCC of the
   full graph contained in `X\O` is reachable from `x_0` by an `O`-avoiding
   path (equivalently no closed end component within the `O`-avoiding
   subgraph; after stopping at `O`, every reachable bottom SCC meets `O`);
2. every GF-fair run **eventually stays in `O`** iff every reachable bottom
   SCC of the unstopped full graph is contained in `O`;
3. every GF-fair run **visits `O` infinitely often** iff every reachable
   bottom SCC of the full graph intersects `O`.

The `O`-closed special case plus weak stabilization (every reachable state can
reach `O`) implies all reachable bottom SCCs are in `O`; this is Gouda's
Theorem 8 setting (Gouda 2001, p. 116 definition of weak stabilization, which
*includes* closure; pp. 120–121 strong fairness definition and Theorem 8).
Closure is a hypothesis of that theorem, **not a necessary condition** for
GF-robust eventual staying or recurrence.

Exact script witnesses (D1–D10; all finite, exact):

* **D1 (closure not necessary for eventual staying).** `x0 -e1-> y -e2-> b`,
  `b -e3-> b`; `O={x0,b}` is not closed (`x0→y∉O`), yet the only infinite run
  stays in `{b}⊆O` and is GF-fair. So "GF implies stabilization only if `O` is
  closed" is false as a general implication.
* **D2 (closure not necessary for recurrence).** `x0 -a-> o -b-> x0`,
  `O={o}`: `O` is not closed (`o→x0∉O`) and the bottom SCC `{x0,o}` is not
  contained in `O`, but the GF-fair run visits `o` infinitely often.
* **D3 (closure insufficient without weak stabilization).** `O={z}` closed
  (`z→z`), `x0 -p-> fail -f-> fail`; the GF-fair `fail^ω` avoids `O`, and `O`
  is unreachable. Thus closure alone also does not imply GF-robustness.
* **D4 (finite-run convention).** `x0 -g-> O -stay-> O` and `x0 -p-> fail`
  terminal: all infinite GF-fair runs reach `O`, but the finite maximal
  `x0→fail` fails; fairness over infinite runs does not exclude terminal
  failures.
* **D5 (GF transition granularity collapses parallel actions).** One state `s`;
  three labelled actions `a,b,c` all self-loop `s→s`. The run `a^ω` is
  GF-fair (the only state transition `(s,s)` occurs infinitely often) but is
  not event-strong-fair (`b,c` are enabled infinitely often and never fire).
  Thus `gouda_transition_fair=true` alone does not imply all parallel actions
  fire; the committed B all-VAC lasso's stronger event-strong claim relies on
  its verified round-robin loop that fires all six `disrupt_i`.
* **D6 (weak vs strong/GF).** `x0 -r-> x1`, `x1 -r-> x0`, `x1 -g-> G`; the
  toggling run is weakly fair (`r` always enabled, fires; `g` is never
  continuously enabled) but not event-strong or GF (`g` enabled at recurring
  `x1`, never fires). This matches B2 T5.
* **D7 (label-strong weaker than GF).** `q -e-> G`, `q -r-> q2`,
  `q2 -e-> q2`, `q2 -r-> q`; the periodic run
  `q -r-> q2 -e-> q2 -r-> q ...` fires label `e` infinitely often (label-strong
  fair) but never takes `(q,G)` while `q` recurs, so GF fails. This matches B2
  T8.
* **D8 (T3 measure-zero fair failure; KL limitation).** States `00,10,G`;
  `00 -a-> 10`, `10 -b-> G`, `00 -r-> 00`, `10 -r-> 00` (site 1: `a,b`; site 2:
  `r`). Under `P_UE`, exact absorption is `p00=p10=1` (equations
  `p00=(p10+p00)/2`, `p10=(1+p00)/2`). But the deterministic alternating
  site-fair schedule `site1,site2,...` runs `a r a r...` and avoids `G`. Its
  `P_UE` prefix probability is `2^{-n}→0`, and a deterministic alternating
  policy pays `1` bit per step relative to `P_UE` (horizon `n` cost `n` bits,
  infinite sum `+∞`). Here `I_sel(P_UE goal)=0` and `P_UE` reaches `G` a.s.,
  yet universal site/weak-fair robustness fails. KL/selection bounds constrain
  positive-baseline events and cannot certify every-run fair robustness.
* **D9 (positive-measure fair trap is visible to `I_sel`).** `s0` has `g→G`
  with probability `1/2` and `f→trap` with probability `1/2`;
  `trap -r-> trap`. The fair avoiding run has positive `P_UE` probability
  `1/2`; `P_UE(G)=1/2`, `I_sel=1` bit. Unlike D8, this failure is visible to
  the binary KL bound.
* **D10 (committed B lane data cross-check).** Full-action path6/cycle6:
  reachable states `983/1217`, goal states `25/44`; event-strong-fair avoiding
  SCC sizes `[706,1]`/`[690,1]`; Gouda-transition-fair avoiding SCC sizes
  `[1]`/`[1]`. The verified trivial lasso has prefix `disrupt_0,disrupt_2`
  leading to all-VAC, loop all six `disrupt_i`, all prefix/loop states non-goal,
  `event_strong_fair=true`, `gouda_transition_fair=true`. Disruption-free
  terminal counts are `(160,35,125)` path and `(624,212,412)` cycle; infinite-run
  fairness is vacuous there and `125/412` non-goal terminals remain. These match
  the committed data and its 16 tests.

### 5.2 Fairness corrections to Round-1 B

1. **Closure sentence in B1 REPORT Proposition 3.** "finite-state weak
   stabilization plus strong fairness implies stabilization only if the target
   predicate `P` is closed under transitions" misstates Gouda 2001: weak
   stabilization *by definition* includes `P` closed (p. 116), and Theorem 8
   (pp. 120–121) is an implication under that definition. For general `O`,
   closure is not necessary for GF-robust eventual staying (D1) or recurrence
   (D2), and not sufficient without reachability (D3). Replace it with the
   exact bottom-SCC criterion of §5.1 (already stated by B2 T3.1 and the
   Round-1 synthesis).
2. **"Level 4 does not imply level 3" direction.** In the finite full-support
   no-terminal regime with run-level GF, Round-1 B2 Theorem 7.1 proves
   `P_E(reach G)=1` (`L3`) ⇔ no reachable non-goal bottom SCC ⇔ GF-fair
   robustness (`L4`). So `L4⇒L3` holds there; what fails is the inference from
   *a single run's fairness* to organization, and weaker fairness notions do
   not give `L3⇒L4` (D8/T3). Moreover, in the full-action path6/cycle6 world
   the all-VAC lasso's prefix has positive `P_UE` probability and all-VAC is an
   absorbing non-goal trap, so both typical `L3` and fair `L4` fail in that
   world; it is not a level-3-vs-level-4 separator. The `L5` non-implication
   (repair closure not supplied) remains valid.
3. **Fairness scope.** "Only the trivial all-VAC singleton SCC survives" is a
   statement about GF-fair runs *avoiding the goal* (SCCs of the non-goal
   reachable subgraph and their transitions, including transitions to goal as
   `gouda_leaves`). In the full graph, bottom SCCs may contain both goal and
   non-goal states because `G` is not closed under `disrupt`; "visits `G`
   infinitely often" and "eventually stays in `G`" are distinct predicates
   (§5.1 clauses 2–3). The B data correctly uses the goal-avoiding subgraph;
   the prose should name that scope.
4. **`gouda_transition_fair=true` granularity.** GF is over state transitions;
   it collapses parallel labelled actions (D5). The B lasso's verified
   round-robin loop supports `event_strong_fair=true` separately; do not infer
   event-strength from the GF flag alone.
5. **"`P_UC` is the physically natural causal-class baseline" (B1 REPORT
   §Causal equivalence).** This is an unsupported modeling preference, not a
   theorem. `P_UC` is a declared global class-uniform law, not generally
   implementable by a local online scheduler and dependent on the supplied
   read/write independence relation. State it as one declared baseline among
   others (`P_UH,P_UE,P_US,P_UC`) and declare any within-trace lift needed for
   history-level probabilities.

## 6. Round-1 B claim dispositions after E4

| Round-1 B claim / location | E4 status | Correction / evidence |
|---|---|---|
| B1-C1, B1-C2 calibration counts/monotonicity | **verified** | Script cross-checks path/cycle terminal and fixed-length trace data; B tests 16 pass |
| B1-C3 `P_UE=P_US` disruption-free; full-action TV values | **verified** | B data/pytest; no discrepancy (not re-derived from Stage-1 here beyond read-only cross-check) |
| B1-C4 scalar probability ≠ scheduling law; trace≠linearization | **verified** | path6 L5/L6 class masses, TV 7/20; cycle6 184 classes vs 32 endpoints; `T1(k)` table |
| B1-C5 / B1 REPORT Thm1 selection/KL/sandwich | **sound with qualifications** | Add: `E_P[I]` log bound is `q=1`; equality requires `p>0,P≪P_UE`; attainment is over unrestricted history-dependent policies; state-only classes can have overhead (A8: 3 bits time-homogeneous, 1 bit time-indexed vs `log2(8/7)` bits) |
| B1-C6 forcing game | **verified by B lane pytest** | `test_intervention_game_exact` passes in the 16-test run; not independently re-derived in E4 |
| B1-C7 fairness failures / all-VAC lasso | **verified with scope corrections** | Data/lasso/walk verified; name goal-avoiding subgraph scope; GF flag alone does not give event-strong (D5); full-action world fails L3 and L4 together (D10) |
| B1-C8 disruption-enabled policy rarities | **verified via B data/tests** | Exact fractions match committed results; no discrepancy |
| B1-C9 asymptotic rarity/multiplicity conjecture | **open (unchanged)** | Recast using `c_0=log2(1/p)+log2 N_eff` with a declared lift; T5/E5 `P_T` regime row corrected (T1(k) is multiplicity-dominated at history level, §4.1) |
| B1-R1, B1-R2 refutations | **verified** | Same evidence as B1-C4/B1-C7 |
| B2 Lemma 3.3 / Remark 3.3a / Remark 3.4 | **sound with support qualifier** | `q_min` zero-mass issue B2; `d_2` general bound A1–A7; Remark 3.4 A6; equality over history-dependent policies A8 |
| B2 Definition 1.2 global operational independence | **already corrected upstream** | Non-vacuity/SB0; E2 Lemma 1 and Round-2 protocol §4.2; E4 verifies SB0 |
| next-cycle plan T5/E5 `P_T` row | **corrected** | Trace-level vs history-level `P_T` lift; T1(k) uniform-lift `N_eff=k!`, `c_0=k+log2(k!)`; class-atomic lift gives `N_eff=1,c_0=k` but is an extra choice (§4.1) |

No Round-1 B claim was found to be *refuted* on its own declared hypotheses in
the four attacked areas; the principal corrections are scoping/qualification
and the trace-uniform history-level `T1(k)` error in the next-cycle plan.

Minor horizon note (outside the four attacked areas): the next-cycle plan's
`T4` stutter chain `D(L,T)` states adversarial forcing number `F=L`; this
presumes the declared finite horizon `T≥L`. For `T<L` the goal is impossible
within the horizon (no finite forcing number), and with no finite horizon an
adversarial environment can stutter every uncontrolled step forever. This does
not affect the `I_sel=C_KL=0` versus `c_0=L` separation.

## 7. External literature ledger (primary sources read)

Tags: **[read]** = primary text fetched/read this session (PDF/page locators
from extraction); **[via]** = definition/quote verified in a primary source
that attributes it; no novelty is claimed for any standard result.

1. **[read]** M. G. Gouda, "The Theory of Weak Stabilization," WSS 2001, LNCS
   2194, pp. 114–123, DOI 10.1007/3-540-45438-1_8. PDF
   `https://www.cs.utexas.edu/~gouda/papers/conference/The%20Theory%20of%20Weak%20Stabilization.pdf`:
   p. 115 (computations infinite, at least one action enabled); p. 116 (state
   predicate closed; weak stabilization to `P` = `P` closed + every state has a
   computation reaching `P`); p. 120 (strong fairness definition: every
   transition `(p,q)` with `p` recurring occurs infinitely often; definition of
   stabilization under strong fairness); pp. 120–121 Theorem 8 (finite +
   weakly stabilizing ⇒ stabilizing under strong fairness). Used for §5 closure
   correction.
2. **[read]** Y. Polyanskiy and Y. Wu, *Information Theory: From Coding to
   Learning*, 2022 draft, `https://people.lids.mit.edu/yp/homepage/data/itbook-2022.pdf`:
   Theorem 2.13 (chain rule), p. 28; Theorem 2.15 (DPI for KL divergence),
   p. 31; Corollary 2.17 (binary divergence `d(P[E]||Q[E]) ≤ D(P||Q)`), p. 31;
   equality in DPI iff conditional KL `D(P_{X|Y}||Q_{X|Y}|P_Y)=0`. Used for §2.
3. **[read]** A. Mazurkiewicz, "Introduction to Trace Theory," in *The Book of
   Traces* (Diekert–Rozenberg, eds.), World Scientific 1995, Ch. 1, DOI
   10.1142/9789814261456_0001; PDF
   `https://www.mimuw.edu.pl/~sl/teaching/23_24/TW/LITERATURA/book-of-traces-intro.pdf`:
   eq. (1.4) p. 8 (trace congruence `ab≡ba` for independent pairs); Theorem
   1.4.8 p. 18 (trace monoid ≅ dependence-graph monoid); eq. (1.38) p. 23
   (occurrence ordering = intersection over representatives); Proposition
   1.6.3 p. 24, Proposition 1.6.4 pp. 24–25 (linear extensions ↔
   representatives); Theorem 1.6.5 p. 25 (`Ord([w])=Ord((w))`). Used for
   linearization = linear extension of causal poset (§4).
4. **[read]** E. M. Clarke, O. Grumberg, M. Minea, D. Peled, "State space
   reduction using partial order techniques," *STTT* 2 (1999) 279–287, p. 281:
   independence = enabledness + commutativity for every state; `n!`
   orderings vs `n+1` states. PDF
   `https://www.cs.cmu.edu/~emc/papers/Papers%20In%20Refereed%20Journals/Space%20Reduction%20Using%20Partial%20Order%20Techniques.pdf`.
   Used for the sound independence/linearization distinction and SB0.
5. **[read]** E. Todorov, "Linearly-solvable Markov decision problems," NIPS 19
   (2006), pp. 1369–1376, PDF p. 2, eq. (4):
   `r(i,u)=KL(p_i(u)||p_i(0))`; total cost eq. (6). PDF
   `https://proceedings.neurips.cc/paper_files/paper/2006/file/d806ca13ca3449af72a1ea5aedbed26a-Paper.pdf`.
   Used only to identify the per-step KL control-cost reading; no novelty claim.
6. **[read]** S. Dubois and S. Tixeuil, "A Taxonomy of Daemons in
   Self-Stabilization," arXiv:1110.0334v1 (2011), p. 6: Definitions 3–5
   (weak, strong, Gouda fairness) and Proposition 2 strict hierarchy
   `GF ⊊ SF ⊊ WF ⊊ D`. PDF `https://arxiv.org/pdf/1110.0334`. Used for the
   fairness hierarchy comparison in §5; Gouda's own p. 120 definition is the
   primary GF definition used.
7. **[via]** Doob `h`-transform conditioning identity attributed by E2 to
   D. A. Levin, Y. Peres, E. L. Wilmer, *Markov Chains and Mixing Times*,
   2nd ed., AMS 2017, §17.6.1, pp. 255–256; E2 is the primary reading for that
   locator and Corollary 1. I did not independently fetch this book this
   session; the identity is used only as context for policy-class attainment,
   and E4's A8 is self-contained exact algebra.
8. **Internal read-only records:** `notes/spontaneous_organization/programs/
   B_scheduling_team1.md`, `B_scheduling_team2.md` (especially Lemma 3.1–3.3,
   Remark 3.3a, Remark 3.4, T1–T8), `next_cycle/scheduling_theorem_plan.md`
   (T1–T5, E5), `ADVERSARIAL_REVIEW_ROUND1.md`, `SYNTHESIS_ROUND1.md`,
   `notes/spontaneous_organization/round2/E2_selection_attribution.md`,
   Round-2 `orientation.md`, `OPERATOR_DIRECTIVE.md`,
   `PROTOCOL_AND_EVALUATION.md`, and committed B lane `REPORT.md`,
   `scheduler_info.py`, `data/results.json`, `test_scheduler_info.py`.

## 8. Verification record and residual risks

Commands run (all read-only; `PYTHONDONTWRITEBYTECODE=1`; no files written by
the script):

```
cd /home/erikg/causal-fabric
PYTHONDONTWRITEBYTECODE=1 python3 \
  experiments/spontaneous_organization/round2/e_scheduler_information/scheduler_checks.py
# -> SUMMARY checks=104 failures=0 (exit 0)

cd experiments/spontaneous_organization/lanes/b_scheduling
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider test_scheduler_info.py
# -> 16 passed in 2.48s
```

Artifact hashes (validated script and read-only B data):

* `scheduler_checks.py` SHA-256
  `ca2ddb21185fa12d98158e37e131ae4dc9ed6e82a13ccbf8b8d9e58d9970f47c`
* read-only `experiments/spontaneous_organization/lanes/b_scheduling/data/results.json`
  SHA-256 `d0d01482e1b367ecd380f232d517a9f66ef7ddf7c08551d06031062b7797fdd2`

`git status --porcelain` shows no staged files (`??` untracked Round-2
directories only at the time of the check; no `git add`). `scheduler_checks.py`
writes no files; `__pycache__` from E3 pre-existed and my generated
`scheduler_checks.pyc` from an earlier `py_compile` was removed.

**Residual risks / open:**
* Infinite-horizon KL/control cost and measure-zero fair failures: D8 shows
  finite-horizon `I_sel=0` cannot capture universal fair robustness; no
  asymptotic theorem for per-step KL of fair policies is claimed.
* The policy-class gap A8 is a finite non-state/endpoint goal example; general
  characterization of minimal memory for attaining `P0(.|G)` in arbitrary
  event worlds is open.
* `q_min` for history-dependent baselines requires a positive infimum over
  reachable prefixes; B4 shows horizon dependence and no uniform finite bound.
* Trace equivalence depends on declared read/write footprints (representation
  relative); B lane class counts are exact for its footprint; no intrinsic
  causal-history count is claimed.
* Fairness granularity names are not standardized (Gouda transition vs
  event/site/weak/strong); every claim here names its granularity and finite-run
  convention. Gouda's 2001 model assumes infinite computations and at least one
  enabled action per state; finite paths need a separate convention.
* Round-1 B lane B1-C6 forcing-game and full Stage-1/TV re-derivations were not
  independently recomputed here; only the committed data/pytest checks and the
  stated cross-checks were verified.
* No physical/quantum/gravity/agency claim is made.
