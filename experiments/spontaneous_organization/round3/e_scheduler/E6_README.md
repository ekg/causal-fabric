# E6 — Resource-constrained endogenous scheduling and selection attribution

*Round 3, Program E (scheduler information and causal histories), subprogram E6.
Governing vision: [`DIRECTION.md`](../../../../DIRECTION.md).*
*Exact finite models and counterexamples only; no external planner, no global
clock, no metric/lattice/geometry, no physical/quantum/gravity/agency or
evolutionary-selection claim, and no novelty claim.*

Artifacts in this directory:

- `e6_core.py` — finite one-site-write event worlds, exact raw UE/US
  branch-product weights, completion masses and UH laws, exact rational KL
  certificates, state/history kernels, Doob `h`-transform, and all world
  constructors.
- `run_study.py` — computes and asserts all exact results; writes
  `data/e6_results.json`.
- `check_e6.py` — independent recomputation of every reported value
  (separate enumeration/KL recursion; writes no files) plus fourteen tamper
  probes on the fixed-horizon early-termination block.
- `test_e6.py` — 19 pytest checks.
- `data/e6_results.json` — single generated data artifact (exact integer and
  rational-string leaves; only `*_bits_approx` fields are display floats).
- `E6_MANIFEST.json` — hashes, commands, note word count.

## 0. Orientation record (AGENTS.md §"Required orientation")

1. **Conceptual question from `DIRECTION.md`.** Sustained organization must be
   distinguished from an organization produced only by external selection or an
   unconstrained global schedule. `DIRECTION.md` asks what a causal fabric must
   support for organization to persist and develop, and requires separating
   observable behaviour/interventions, causal realization, and representation.
   Program E's open Round-2 items were: resource-constrained *endogenous*
   scheduling (whose control resource is inside the world), local
   implementability of history/trace-uniform laws, and attribution of apparent
   organization to external selection versus accumulated internal control.
2. **Alternatives and assumptions.** An observed goal probability or selection
   cost can reflect (i) which uniform reference weighting is used — raw
   enabled-event (UE) or enabled-site (US) branch products (probability laws
   on terminal histories, subprobability completion masses on early-terminating
   fixed-horizon sets, or completion-conditioned `P^cond = P^raw/Z`), or
   complete legal histories (UH); (ii) an external
   history-dependent selector using distinctions not stored in the world;
   (iii) a state-feedback ("consistent") scheduler reading only current
   internal state, including accumulated structure; (iv) an internal token
   budget consumed per controlled decision; or (v) reusable structure built by
   an earlier event that changes later enabled sets. Worlds are finite
   one-site-write local-event systems; resources are explicitly declared
   wrappers/registers, not claimed intrinsic. Fixed-length and terminal-history
   models are both used and named. No global clock or step counter is supplied:
   depth-indexed or global-counting policies are classified as external.
3. **Advance, boundary, failure.** Advance is exact separation of these
   scheduler classes and attribution components: a baseline-separating world
   (`W_tri`), an exact external-vs-internal memory ladder (`W_raw`, `W_flag`,
   `W_depth`, `W_flag_build`), a tight consumed-token capacity lower bound with
   a rule-relative build-event counterexample (`W_ladder`, `W_charge`), and an
   exact reusable-structure credit that grows linearly with reuse `r`
   (`W_reuse`). Boundary/counterexamples are as valuable as the positive
   bounds: the ordering of UE and US is world-dependent; the exact Doob
   state-feedback bound applies to absorbing endpoint reachability but not to
   the fixed-horizon path goal of `W_raw` without internal memory; `P_UH` is
   not a consistent state-feedback kernel on a state revisited across depths;
   on a fixed-horizon truncation with early termination the raw UE/US products
   are only subprobability weights (`W_ladder(4,2)` horizon 4: completion
   mass `1/8`, not a probability law) and need completion conditioning or the
   terminal-history convention; and one `set t:=L` event supplies the same
   control capacity as `L` unit charge events with identical selection KL, so
   build-event counts are rule-relative. Failure would be treating a uniform
   law, selection KL, or build-event count as an intrinsic scalar attribution,
   or silently importing an external clock/selector as "internal".
4. **Avoiding count/checklist progress.** The 525 independent checks, 19 tests,
   14 tamper probes and JSON leaves are verification scaffolding, not progress
   measures. The content is the exact class separation and the
   boundary/counterexample structure above.
5. **Unresolved and redirection.** Infinite-horizon/per-step control cost,
   continuous or nonlinear internal resources, arbitrary memory-minimization
   (Myhill–Nerode style) for path goals, endogenous budgets that are maintained
   and renewed by the organization over unbounded histories, and local
   implementation of trace-uniform laws remain open. Findings redirect Program
   E toward renewable organization-maintained control resources and toward
   policy-class-relative attribution rather than baseline-free scalars.

## 1. Framework

A **finite one-site-write event world** is `W = (X, x0, A, En, δ)` with finite
states `X` (tuples of site values), actions `A`, and for each state
`En(x) ⊆ A` the enabled actions; each `a ∈ En(x)` writes exactly one site
(`δ(x,a)` differs from `x` in at most that coordinate). A **history** is a legal
word `h = a_1…a_t`. We use either all legal words of fixed length `L`, or all
maximal terminal histories.

For a declared finite history set `H` with goal subset `Γ ⊆ H` (endpoint-defined
or path-defined, always declared), define the raw branch-product weights

```
P^raw_UE(h) = ∏_t 1/|En(x_{t-1})|,                    (uniform enabled events)
P^raw_US(h) = ∏_t 1/(S(x_{t-1})·|En_{site(a_t)}(x_{t-1})|),  (uniform enabled sites)
P_UH(h) = 1/|H|.                                  (uniform histories)
```

`P^raw_UE` and `P^raw_US` are defined as raw branch-product weights on any
declared finite history set `H`. They are probability laws only when their
total mass is 1 — in particular when `H` is the maximal terminal history set of
an absorbing/terminating world (every branch terminates), or a fixed-length
set with no early termination. For a fixed-length history set `H` that
truncates branches which terminated earlier, the raw totals are subprobability
completion masses

```
Z_UE = Σ_{h∈H} P^raw_UE(h) ≤ 1,    Z_US = Σ_{h∈H} P^raw_US(h) ≤ 1,
```

while `P_UH = 1/|H|` is normalized on any nonempty finite `H`. When a
normalized fixed-horizon law is needed, use the completion-conditioned law
`P^cond = P^raw / Z`; every calculation below declares whether it uses raw
subprobability weights, the completion-conditioned law `P^cond`, or the
maximal terminal-history law. In code and `data/e6_results.json` the keys
`P_UE` and `P_US` hold these raw weights; `raw_weight_dicts` reports the
completion masses `Z` and `law_dicts(records, normalize=True)` (=
`normalized_law_dicts`) returns `P^cond`.

`P^raw_UE` and `P^raw_US` are local state-feedback kernels (`S(x)` is the
number of sites with at least one enabled event at `x`): on the maximal
terminal histories, and on any fixed-length set without early termination,
they define probability laws, while fixed-horizon truncations with early
termination define subprobability laws unless normalized by the completion
mass `Z`. `P_UH` is a global counting law, which may depend on remaining depth
or completion counts not present in the state.

**Policy evaluation API (`policy_histories`, `policy_law`, `policy_goal_law`,
`policy_completion_mass`).** `policy_histories(world, kernel, length=None,
stats=None)` returns induced history records. With `length=None` it uses the
terminal-history convention unchanged (record at terminal states/dead ends).
With a fixed `length` it stops after exactly `length` successful events; a
branch that reaches a terminal state (`world.is_terminal` true, even if it
still has enabled events) or a state with no enabled events before `length`
terminates early, contributes no length-L history, and the kernel is not
called there. Kernel validation (support subset of enabled actions,
nonnegative probabilities, total 1) remains enforced on active branches. If
`stats` is passed, it records `history_count`, `completion_mass`,
`early_termination_mass`, `early_termination_deficit = 1 - completion_mass`,
and `early_terminated_branches` (word, state, P, depth, reason `"terminal"` or
`"no_enabled_events"`). `policy_completion_mass` returns the raw completion
mass `Z`. `policy_law(..., normalize=False)` returns the raw branch-product
(sub)probability law (completion mass in `[0,1]`; mass `>1` is rejected); with
`normalize=True` it returns `P^cond = P^raw/Z` and raises `ValueError` if
`Z=0`. `policy_goal_law(..., normalize=False)` returns `(raw_goal_mass,
raw_law)`; with `normalize=True` it returns `(normalized_goal_prob,
normalized_law)` where `normalized_law = raw_law/Z` and `normalized_goal_prob =
raw_goal_mass/Z` (the goal probability under the completion-conditioned law).
The goal-conditional law `raw_law(.|Γ)` (mass 1 on the goal subset) remains
the separate `conditional_law` operation. For `W_ladder(4,2)` at horizon 4
both `uniform_ue_kernel` and `uniform_us_kernel` return exactly the two
length-4 histories (all-good goal word and last-stage poison), raw `P=1/16`
each, raw total/completion mass `Z=1/8`, early-termination mass/deficit `7/8`
(dropped stage-0/1/2 poison branches of masses `1/2`, `1/4`, `1/8`),
normalized `P^cond=1/2` each, raw goal mass `1/16`, completion-conditioned
goal probability `1/2`, and goal-conditional mass `1` on the unique goal word.

**Scheduler classes.**

- **External history-dependent kernel**: `π(a | h_{<t})`, an arbitrary
  nonanticipative distribution over `En(x_{t-1})` allowed to use the whole
  prefix, a supplied step counter, or global completion counts.
- **Internal structure-dependent (consistent) kernel**: `π(a | h_{<t}) =
  π(a | x_{t-1})`; the distribution depends only on the current full internal
  state (including accumulated structure coordinates). This is the consistent
  state-feedback scheduler of Chatzigiannakis et al. (Definition 2, p. 5).
- **Coarse/projection kernel**: `π(a | κ(x))` for a declared projection `κ`
  erasing accumulated structure coordinates.
- **Control-token internal scheduler**: a declared internal counter; each step
  whose kernel differs from the UE baseline consumes one token; tokens start at
  `t0` and are created only by declared charge events/rules.

A kernel on a declared history set induces weights `P_π(h) = ∏_t π(a_t |
h_{<t})`; these are probability laws on the maximal terminal-history set (or a
fixed-length set without early termination) and subprobability weights
otherwise. The **selection cost** relative to a declared normalized baseline
`P0` is `D_KL(P_π || P0)` in bits. For rational laws this is certified exactly
as `(1/D) log2 R` (see §5).

## 2. Exact lower bound used throughout

**Proposition 0 (binary KL forcing bound; finite specialisation of E2/E4).**
Let `P0` be a baseline on finite `H`, `Γ ⊆ H`, `q = P0(Γ) > 0`. For any law `P ≪
P0` with `P(Γ) = 1`,

```
D_KL(P || P0) = log2(1/q) + D_KL(P || P0(.|Γ)) ≥ log2(1/q),
```

with equality iff `P = P0(.|Γ)`. For general `p = P(Γ)`:
`D_KL(P||P0) = d2(p||q) + p D_KL(P_Γ||P0_Γ) + (1-p) D_KL(P_Γc||P0_Γc)`.

*Proof.* Substitute `P(h) = P0(h)/q · P(h)/P0_Γ(h)` on `Γ`; group logarithms.
The general form is the binary chain rule (Polyanskiy–Wu, Theorem 2.13 p. 28,
Corollary 2.17 p. 31; recorded in E4). `P0` may be `P_UE`, `P_US`, or `P_UH`
on a declared history set where it is a probability law (maximal terminal
histories, or a fixed-length set without early termination); on an
early-terminating fixed-horizon set the completion-conditioned law `P^cond` is
used instead. Every use below is checked by exact rational certificate. QED.

## 3. Exact models and results

All values below are exact rationals; `log2` values are written as `log2(c)`.
Full word weights and certificates are in `data/e6_results.json`. Unless stated
otherwise, the fixed-horizon worlds in §3.1–§3.2 (`W_tri`, `W_site`, `W_raw`,
`W_flag`, `W_depth`, `W_flag_build`) have no early termination, so their raw
`P^raw_UE`/`P^raw_US` totals equal 1 and those weights are probability laws;
§3.3 states the ladder's terminal-history convention and the horizon-4
early-termination boundary.

### 3.1 Baseline separation (`W_tri`, `W_site`)

`W_tri`: three sites, initial `(0,0,0)`, fixed horizon 2. At the initial state
`a,c` write site 0 and `b` writes site 1; after `a` one forced `a'` follows;
after `c` two events `c1,c2` write sites 2 and 1; after `b` two events `b1,b2`
write sites 2 and 0. Goal: site 2 equals 1. Five legal words, three goal words.

| word | `P_UE` | `P_US` | `P_UH` | goal |
|---|---:|---:|---:|---|
| `a a'` | 1/3 | 1/4 | 1/5 | yes |
| `b b1` | 1/6 | 1/4 | 1/5 | yes |
| `b b2` | 1/6 | 1/4 | 1/5 | no |
| `c c1` | 1/6 | 1/8 | 1/5 | yes |
| `c c2` | 1/6 | 1/8 | 1/5 | no |

Consequences (all exact):

- `q_UE = 2/3`, `q_US = 5/8`, `q_UH = 3/5`, exact order
  `q_UH = 3/5 < q_US = 5/8 < q_UE = 2/3`. Pairwise total-variation distances:
  `TV(UE,UH) = 2/15`, `TV(US,UH) = 3/20`, `TV(UE,US) = 1/6`.
- Minimum forcing costs are distinct and ordered
  `log2(3/2)` (UE) < `log2(8/5)` (US) < `log2(5/3)` (UH); each conditional
  law `P0(.|Γ)` attains the bound of Proposition 0.
- The same **state-feedback deterministic plan** `a,a'` has exact costs
  `log2 3` (UE), `log2 4 = 2` bits (US), `log2 5` (UH): a common internal
  policy is attributed different selection information under different
  declared baselines.
- UE and US are consistent state-feedback kernels (verified by induced word
  laws). The UE plan sandwich: `b_min = 3`, `N_G = 3`, `q b_min = N_eff = 2`;
  `log2(3/2) ≤ log2 3 ≤ log2(3/2)+log2 3`.

`W_site`: one state, site 0 has one event `a`, site 1 has two events `b,c`,
fixed horizon 2, goal = first event is `a`. Then `q_UE = q_UH = 1/3` while
`q_US = 1/2`; `P_UE = P_UH` per word; `TV(US,UE) = 7/36`.

**Counterexample C1 (no universal site/event ordering).** `W_tri` has
`q_UH = 3/5 < q_US = 5/8 < q_UE = 2/3`, while `W_site` has
`q_US = 1/2 > q_UE = q_UH = 1/3`. There is no world-independent claim that
uniform-site scheduling is more or less selective than uniform-event
scheduling.

### 3.2 External history vs internal accumulated structure

`W_raw`: one site, one state, two self-loop events `a,b`, fixed horizon 2,
goal = word contains at least one `a`. All three uniform laws coincide (no
early termination; raw totals 1): each of the four words has probability 1/4;
`q = 3/4`; lower bound `log2(4/3)`.

| policy class | min selection KL forcing `Γ` | attained by |
|---|---:|---|
| external history-dependent | `log2(4/3)` | `P_UE(.|Γ)` (naive Bayes/Doob over prefixes) |
| time-indexed open-loop (external clock) | `log2 2 = 1` bit | e.g. `r1=1`, `r2=1/2` |
| consistent state-feedback (no internal memory) | `log2 4 = 2` bits | `a` deterministically at both steps |

Exact facts:

- The external conditional policy has initial distribution `(a:2/3, b:1/3)`,
  after `a`: `(1/2,1/2)`, after `b`: `(1,0)`. The same state 0 follows both
  prefixes `a` and `b`, so no state-feedback kernel can equal it; its KL is
  exactly `log2(4/3) = log2(1/q)`.
- Any consistent state-feedback policy on `W_raw` is an i.i.d. choice with
  parameter `r`; `P(goal) = 1-(1-r)^2`. Forcing requires `r=1`, giving
  `δ_{aa}` and KL `log2 4 = 2` bits. A grid `r ∈ {0,1/4,1/2,2/3,3/4}` is
  recorded to confirm `P(goal)<1`.
- Any time-indexed open-loop pair `(r1,r2)` forcing the goal must have
  `r1=1` or `r2=1`; its KL is `1 + d2(other||1/2) ≥ 1`, attained at
  `(1,1/2)` or `(1/2,1)` with KL `log2 2 = 1` bit.

`W_flag`: one site, **five** executable states `0,1,2,3,4`:

- state `0` is a distinct initial decision phase, with enabled actions
  `a1,b1`;
- state `1` is the first-event memory state after `a1`, with enabled actions
  `a2,b2`; both continuations reach goal state `3`;
- state `2` is the first-event memory state after `b1`, with enabled actions
  `rescue,fail`; `rescue` reaches goal state `3` and `fail` reaches state `4`;
- state `3` is the goal terminal state; state `4` is the fail terminal state.

The executable therefore has five states total: three nonterminal decision
states (`0,1,2`) and two terminal states (`3,4`). The first-event memory is one
binary distinction separating states `1` and `2`; a fixed-width label for the
five states uses `ceil(log2 5) = 3` bits, and labeling the three decision
states uses `ceil(log2 3) = 2` bits. The one-bit reading counts only the
first-event memory distinction, not the separate initial decision phase. Fixed
horizon 2. Legal words and the `P_UE` (= `P^raw_UE`, raw total 1) word law are
the same four equiprobable words as `W_raw` up to label isomorphism, and
`q = 3/4`. The state-feedback
Doob policy (state 0: `a1=2/3,b1=1/3`; state 1 (`a1` seen): `a2=b2=1/2`;
state 2 (`b1` seen): `rescue=1,fail=0`) forces the goal with KL exactly
`log2(4/3)` — the unrestricted lower bound. Its exact phase decomposition is:
state `0` contributes `(1/3) log2(32/27) ≈ 0.0817` bits (it is non-uniform),
state `1` contributes `0`, and state `2` contributes `(1/3)·1 = 1/3` bit (its
kernel is deterministic and state 2 is reached with probability `1/3`); total
`(1/3) log2(32/27) + 1/3 = log2(4/3) ≈ 0.4150` bits. Thus the one-bit
first-event memory closes the external-history gap only together with the
separate initial decision phase and the post-`b1` deterministic decision.

`W_depth`: one site, events `a:0→0`, `b:0→1`, `c:1→1`; fixed horizon 2; legal
words `aa` (fail), `ab` (goal), `bc` (goal). `q_UE = q_US = 3/4`,
`q_UH = 2/3`. State 0 is reached at depth 0 and again after prefix `a`. Under
`P_UH` the conditional at state 0 is `(a:2/3,b:1/3)` at depth 0 but
`(a:1/2,b:1/2)` at depth 1; under `P_UE` it is `(1/2,1/2)` at both. Hence
`P_UH` is **not** a consistent state-feedback kernel (it needs depth/global
completion counts), while raw `P_UE` and `P_US` (mass 1 on this fixed-horizon
set) are; a depth-indexed kernel can implement it.

`W_flag_build`: prepend a forced `mark` event to the `W_flag` structure
(one event, branch count 1); the executable has six states (state 0 before
`mark`, then states 1–5 mirroring `W_flag`'s 0–4). Goal histories have length
3, every goal history contains one forced build event, `q = 3/4`, and the
state-feedback Doob KL is still exactly `log2(4/3)`. Accumulating the internal
memory costs one event (and one structural write) but zero selection bits; q
and minimum KL alone do not record that cost.

**Counterexample C2 (external selection is not identified by q or KL).**
`W_raw` and `W_flag` have the same four-word uniform `P_UE` law (raw mass 1)
and the same `q=3/4`; both have an unrestricted policy of cost `log2(4/3)`. In `W_raw` that
cost requires external history memory (or an external clock); in `W_flag` a
consistent state-feedback kernel attains it. A scalar selection cost cannot
tell whether control is external or accumulated; policy-class/state-refinement
analysis is required.

**Boundary (reachability).** The gap above is specific to the fixed-horizon
path goal. For absorbing endpoint reachability, the state-feedback Doob
`h`-transform `π_h(a|x) = P_UE(a|x) h(δ(x,a))/h(x)` attains `log2(1/q)` with no
history memory (E2 Corollary 1; Levin–Peres–Wilmer §17.6.1 pp. 255–256; Todorov
2006 eq. (14) gives the same exponential tilt). The Doob kernels on `W_flag`
and every `W_reuse(r)` verify this attainment.

### 3.3 Control-token capacity bound and rule-relative build count

Let `M = max_{reachable x} |En(x)|`. For a policy `P` on finite histories with
normalized baseline `P_UE` on the same declared history set `H` (e.g. the
maximal terminal-history set, where the raw UE law has mass 1), let
`C(P) = E_P[# { t : π_t(·|h_{<t}) ≠ Uniform(En(x_{t-1})) }]`
be the expected number of non-baseline ("controlled") steps.

**Proposition 1 (token capacity bound).** If `D_KL(P||P_UE)` is finite,

```
D_KL(P||P_UE) = E_P[ Σ_t D_KL(π_t || Uniform(En(x_{t-1}))) ]
              ≤ C(P) · log2 M.
```

Consequently, if `P(Γ)=1` and `q=P_UE(Γ)>0`,
`C(P) ≥ log2(1/q)/log2 M`. If each controlled step consumes one internal token,
tokens start at 0, and each token-build event adds at most one token, then
expected token-build events are at least this amount. If tokens are supplied in
the initial condition, that is an *external initial control resource*, not
accumulated control.

*Proof.* Chain rule for KL along the finite history tree; each non-baseline
kernel on `k` outcomes has `D_KL(π||U_k) ≤ log2 k ≤ log2 M`, with equality at a
point mass. QED.

**Tightness (`W_ladder(L,k)`).** `L` stages; at stage `j` there are `k` enabled
events: `good_j` advances, `k-1` poison events go to a fail sink. On the
maximal terminal-history set of this absorbing world (where `P^raw_UE` and
`P^raw_US` are probability laws, total mass 1) there is a unique goal word
`good_0…good_{L-1}`, `q = k^{-L}`, `M=k`. Forcing requires `C=L` controlled
steps, and `L log2 k = log2(1/q)`, so the bound is exact. Exact instances:
`L=4,k=2`: `q=1/16`, `M=2`, `C=4`, `D=log2 16=4` bits;
`L=3,k=3`: `q=1/27`, `M=3`, `C=3`, `D=log2 27`.

**Boundary (fixed-horizon truncation, `W_ladder(4,2)` horizon 4).** On the
fixed-length-4 history set there are two legal words: the unique all-good word
`good_0 good_1 good_2 good_3` (goal) and `good_0 good_1 good_2 bad_3_1` (stage-3
poison terminating at length 4); poison at stages 0, 1, 2 terminates at lengths
1, 2, 3 and is absent from the length-4 set. The raw weights are
`P^raw_UE = P^raw_US = 1/16` per length-4 word, so the raw totals are the
subprobability completion masses `Z_UE = Z_US = 1/8` (early-termination defect
`7/8` each), not a probability law; `P_UH = 1/2` per word is normalized (total
mass 1). The completion-conditioned law `P^cond = P^raw/Z` gives `1/2` per
length-4 word (`q^cond = 1/2`), and conditioned on the goal it puts mass 1 on
the unique all-good word (`P^raw(.|Γ)` is the same point mass), with forcing KL
`log2 2 = 1` bit. The terminal-history model remains the valid calculation for
the token-bound tightness instance: five terminal histories, raw totals 1,
`q = 1/16`, forcing KL `log2 16 = 4` bits. The
`fixed_horizon_early_termination_ladder4` data block records the raw masses,
`P^cond`, `P_UH`, and the terminal-history comparison; treating raw
fixed-horizon branch products as a probability law is the error this boundary
excludes. The uniform policy kernels `uniform_ue_kernel(w)` and
`uniform_us_kernel(w)` both evaluate this case without raising:
`policy_histories`/`policy_law`/`policy_goal_law` return the two length-4
histories with raw total mass `1/8`, raw `P=1/16` each, normalized `P^cond=1/2`
each, raw goal mass `1/16`, completion-conditioned goal probability `1/2`,
goal-conditional mass `1`, and early-terminated stage-0/1/2 poison branches
dropped with masses `1/2, 1/4, 1/8` (`stats["early_termination_deficit"] =
7/8`).

**Counterexample C3 (build-event count is rule-relative).** `W_charge(L=4,k=2)`
prepends a forced charge prefix to the same ladder. In `inc` mode `charge`
writes `t:=t+1`, so 4 charge events are needed; in `set` mode `charge` writes
`t:=L` in one event. Both worlds have the same state alphabet, the same ladder,
`q=1/16`, the same forced goal word structure and the same selection KL
`log2 16`; yet the goal history contains 4 charge events in `inc` and 1 in
`set`. A one-site-write event can write a large alphabet value in one step, so
"build events ≥ selection bits/log2 M" is not representation-invariant; the
correct token-unit bound holds, but event counts depend on the declared rule.
This is also a counterexample to treating build-event counts as a rule-free
measure of internal control cost.

### 3.4 Reusable structure credit (`W_reuse(r)`)

`W_reuse(r)`: two sites. Initial `R=(0,0)` has two events: `build` writes
structure flag `site0:=1` (`S=(1,0)`), `direct` writes progress `site1:=1`
(`D=(0,1)`). After `build`, `r` forced stages (`k=1` each) reach goal. After
`direct`, `r` two-branch stages (good advances; poison to fail) reach goal or
fail. Terminal histories have `r+2` words.

Exact values for `r=1,…,5`:

| r | `q_UE = q_US` | `q_UH` | `log2(1/q_UE)` | credit `log2(q(S)/q(κS))` | build cost | net credit |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3/4 | 2/3 | log2(4/3) | 1 bit (log2 2) | 1 bit | 0 bits |
| 2 | 5/8 | 1/2 | log2(8/5) | 2 bits (log2 4) | 1 bit | 1 bit |
| 3 | 9/16 | 2/5 | log2(16/9) | 3 bits (log2 8) | 1 bit | 2 bits |
| 4 | 17/32 | 1/3 | log2(32/17) | 4 bits (log2 16) | 1 bit | 3 bits |
| 5 | 33/64 | 2/7 | log2(64/33) | 5 bits (log2 32) | 1 bit | 4 bits |

General exact formulas: `q_UE(R) = 1/2 + 2^{-(r+1)}`, `q_UH = 2/(r+2)`,
`q(S)=1`, `q(κ(S)) = 2^{-r}` where the declared ablation `κ(1,j)=(0,j+1)`
erases the structure flag and maps the post-build state to the unstructured
direct ladder with `r` remaining two-branch stages. Then
`credit_prob = log2(2^r) = r` bits; `credit_plan = r` bits;
build cost `I_UE(build) = log2 2 = 1` bit; net single-use credit `r-1` bits,
growing without bound in `r`. The Doob state-feedback policy attains
`log2(1/q_UE)` exactly, while the deterministic-build policy costs exactly
`log2 2 = 1` bit.

**Counterexample C4 (per-build-event credit is unbounded).** One build event
(of selection cost at most 1 bit) is reused over `r` later stages, eliminating
`r` future two-branch decisions from the ablated unstructured ladder. Hence no
bound of the form "structural credit ≤ constant × build-event count" holds for
reused persistent structure; credit must be amortised against reuse and
declared ablation `κ`, as in E2's attribution profile.

## 4. Selection-attribution summary

For a declared baseline `P0`, goal `Γ`, baseline probability `q`, and declared
projection/ablation `κ`, report at least:

- **selection cost** `C_sel(P) = D_KL(P || P0)` (bits), with the exact bound
  `C_sel ≥ log2(1/q)` for a.s. forcing and exact conditional attainment;
- **internal structure credit** `credit_prob(x) = log2(q(x)/q(κ(x)))` and
  `credit_plan(x) = c(κ(x)) - c(x)` (∞ when ablation makes the goal
  unreachable);
- **build cost** `B(u) = I_UE(u)` (bits) for a legal generating prefix `u` from
  the unstructured initial state, and **structural event count** of `u`;
- **policy-class implementability**: whether the low-cost selector is a
  consistent state-feedback kernel, a depth/global-counting external kernel, or
  needs external history memory;
- **resource model**: whether control is consumed per step (tokens), supplied
  initially (external resource), or stored in reusable structure/rule support;
- **history-set convention**: maximal terminal histories (raw `P^raw_UE`,
  `P^raw_US` are probability laws), a fixed-length set with no early
  termination (mass 1), or a fixed-horizon truncation with early termination
  (raw completion masses `Z_UE, Z_US ≤ 1`, normalized `P^cond = P^raw/Z`, or
  normalized `P_UH`); the convention must be declared with every quoted `q`
  or KL value.

The exact models show each component can vary independently:

- baseline changes `q` and selection cost at fixed world and policy (`W_tri`,
  `W_site`);
- internal state refinement changes implementability at fixed `q`, fixed
  `P_UE` word law, and fixed external cost (`W_raw` vs `W_flag`);
- adding a forced build event changes event cost but not selection KL
  (`W_flag_build`);
- consumed-token lower bound is tight, while build-event counts differ only by
  the charge rule (`W_ladder`, `W_charge`);
- reused structure credit grows linearly with `r` against a fixed 1-bit build
  cost under a declared ablation (`W_reuse`).

No single scalar combines these; attribution is declared-model relative.

## 5. Exact verification and float discipline

`run_study.py` and `check_e6.py` use separate enumerators and separate KL
certificate code. For rational `P,Q` on finite histories and support
`supp(P)⊆supp(Q)`, let `D` be the lcm of denominators of `p_h` and `n_h=p_h D`.
Then

```
KL(P||Q) = Σ_h p_h log2(p_h/q_h) = (1/D) log2( Π_h (p_h/q_h)^{n_h} ),
```

so `KL(P||Q) = log2(c)` iff `R := Π (p_h/q_h)^{n_h} = c^D` exactly, and
`KL(P||Q) ≥ log2(c)` iff `R ≥ c^D`. This is integer/rational arithmetic; no
floating-point comparison is load-bearing. Every JSON float is a key ending in
`_bits_approx` (21 display fields; checker enforces it).

The independent checker additionally verifies the
`fixed_horizon_early_termination_ladder4` block: raw completion masses
`Z_UE = Z_US = 1/8`, `Z_UH = 1`; reported completion masses match raw
word-weight sums; `P^cond = P^raw/Z` and goal-conditional point mass `1`;
normalized forcing KL `log2 2`; the terminal-history comparison (`5`
histories, `q = 1/16`, forcing KL `log2 16`); and the `uniform_policy_api`
sub-block (independent UE/US policy enumeration with early termination: two
length-4 histories, raw `P=1/16` each, total/completion mass `1/8`, normalized
`P^cond=1/2` each, raw goal mass `1/16`, completion-conditioned goal
probability `1/2`, goal-conditional mass `1`, early-termination mass/deficit
`7/8`, and dropped stage-0/1/2 poison branches `1/2, 1/4, 1/8`). It also runs
fourteen tamper probes (the original seven: two wrong raw completion masses,
raw subprobability weights substituted for a normalized law, raw UE claimed
as a probability law, wrong normalized goal probability, wrong terminal `q`,
wrong terminal KL; plus seven policy-block probes: policy raw total mass `1`,
raw subprobability weights substituted for the normalized policy law,
normalized goal probability claimed `1`, completion mass claimed `1`, zeroed
early-termination mass, wrong goal-conditional word, and UE/US history-count
mismatch) that must all be rejected by the block validator. Current status:
`check_e6.py` = 525 checks, 0 failures, 21 documented floats, 14/14 tamper
probes rejected; `test_e6.py` = 19 passed.

Commands from this directory:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 run_study.py
PYTHONDONTWRITEBYTECODE=1 python3 check_e6.py
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider test_e6.py
```

## 6. External literature ledger (primary sources read this session)

Tags: **[read]** primary text fetched/read this session; **[via]** prior
primary-source record from the Round-2 E ledger; no novelty is claimed for any
standard result.

1. **[read]** E. Todorov, "Linearly-solvable Markov decision problems," NIPS 19
   (2006), pp. 1369–1376. PDF
   `https://papers.nips.cc/paper_files/paper/2006/file/d806ca13ca3449af72a1ea5aedbed26a-Paper.pdf`:
   p. 2 eq. (4) defines control cost `r(i,u)=KL(p_i(u)||p_i(0))`; p. 2 eq. (6)
   adds state cost `q(i)`; p. 2 eq. (14) gives optimal controlled transitions
   proportional to `p_ij exp(-v(j))` (the exponential tilt/Doob form). Used
   only to locate the KL-control-cost reading and the state-feedback tilt; our
   finite binary bound is proved directly.
2. **[read]** P. Guan, M. Raginsky, R. Willett, "Online Markov Decision
   Processes with Kullback-Leibler Control Cost," ACC 2012, pp. 1388–1393. PDF
   `https://maxim.ece.illinois.edu/pubs/guan_raginsky_willett_ACC12.pdf`:
   §II p. 1389 defines passive dynamics `P*` and state-action cost
   `f_t(X_t)+D(P_t(X_t,·)||P*(X_t,·))`; §III p. 1390 reviews the KL-control
   Bellman equation and the optimal twisted kernel `P*(x,y)e^{-h(y)}/Λ(x)`
   eq. (4). Context only; no multi-state theorem imported.
3. **[read]** I. Chatzigiannakis, S. Dolev, S. P. Fekete, O. Michail,
   P. G. Spirakis, "On the Fairness of Probabilistic Schedulers for Population
   Protocols," Dagstuhl Seminar Proceedings 09371 (2010). PDF
   `https://drops.dagstuhl.de/storage/16dagstuhl-seminar-proceedings/dsp-vol09371/DagSemProc.09371.4/DagSemProc.09371.4.pdf`:
   p. 5 Definition 1 (probabilistic scheduler may use occurrence/time-dependent
   distributions) and Definition 2 (consistent scheduler = one distribution per
   configuration/state); p. 6 Theorem 3 (consistent positive-on-transitions
   scheduler is fair with probability 1); p. 7 Random Scheduler / State
   Scheduler / Transition Function Scheduler; p. 8 Definition 4
   protocol-oblivious vs protocol-aware. Used for the consistent
   state-feedback vs history/depth-dependent scheduler distinction; their
   fairness theorems are not imported as our bounds.
4. **[via]** Y. Polyanskiy and Y. Wu, *Information Theory: From Coding to
   Learning*, 2022 draft,
   `https://people.lids.mit.edu/yp/homepage/data/itbook-2022.pdf`: Theorem
   2.13 (chain rule), p. 28; Theorem 2.15 (KL data processing), p. 31;
   Corollary 2.17 (binary divergence), p. 31. Locators taken from E4's primary
   ledger; our exact certificates are self-contained and the identity is
   re-derived in Proposition 0.
5. **[via]** D. A. Levin, Y. Peres, E. L. Wilmer, *Markov Chains and Mixing
   Times*, 2nd ed., AMS 2017, §17.6.1 pp. 255–256 (Doob `h`-transform as
   conditioning to hit a target), via E2's primary record; the finite
   acyclic version used here is re-derived in E2 Corollary 1 and checked
   directly on each world.
6. **Internal prior records (read in full):** `notes/spontaneous_organization/
   round2/E2_selection_attribution.md` (selection attribution profile,
   corrected operational independence, Doob Corollary 1, open endogenous
   scheduler interface), `E3_resource_constrained_scheduling.md` (UE/US/UH/UC,
   resource wrappers, additive commutation, open renewable budgets),
   `E4_scheduler_measure_counterexamples.md` (KL equality and policy-class gap
   A8, arbitrary baselines, fairness, trace-lift corrections), and
   `manuscript_necessary_fabric.md` (selection/resource lower bounds, Stage-1
   scope). Round-3 orientation: `notes/spontaneous_organization/round3/
   orientation.md`.

## 7. Scope limits and residual risks

- All worlds are tiny constructed finite instruments with supplied rule tables
  and topology; no claim of spontaneous formation, universal emergence, or
  natural selection is made.
- UE/US are raw local online branch weights: probability laws on maximal
  terminal-history sets and on fixed-horizon sets without early termination,
  and subprobability laws with completion mass `Z ≤ 1` on fixed-horizon
  truncations with early termination (normalize by `Z` to get `P^cond`, or
  use the normalized `P_UH`); UH is always a normalized global counting law.
  Fixed-horizon
  path goals are used for the external-vs-internal memory example; for
  absorbing endpoint reachability the state-feedback Doob policy attains the
  bound, so the gap is goal-class relative. The `W_ladder(4,2)` horizon-4
  truncation has raw UE/US completion mass `1/8` (`7/8` early termination) and
  is not a probability law; the terminal-history model (`q = 1/16`, KL
  `log2 16`) remains the load-bearing ladder calculation. General
  fixed-horizon/path-goal memory minimization is not solved.
- The token bound is about expected controlled steps; it assumes a declared
  token-consumption model. It does not claim a representation-invariant
  build-event count; `W_charge` is the explicit counterexample.
- `W_reuse` credit is relative to the declared ablation `κ` and build-prefix
  cost; changing `κ` or the initial/reference law changes the split (E2
  Proposition 3 non-uniqueness). The single-use net credit is not a claim that
  structure lowers the world's unrestricted forcing cost below `log2(1/q)`.
- `P_UH` non-consistency is shown only on `W_depth`; on worlds where each state
  is reached at a unique depth (e.g. `W_tri`, `W_flag`), a state-feedback
  kernel can reproduce the uniform-word law. No universal non-implementability
  claim is made.
- Infinite-horizon/per-step KL, renewable organization-maintained budgets,
  general internal controller minimization, and local implementability of
  trace-uniform laws remain open.
- No physical, quantum, gravitational, agency or evolutionary-selection lift is
  made or claimed; no novelty is claimed for KL control, Doob transforms,
  consistent schedulers, trace theory or the binary divergence bound.

## 8. Changed files

- `experiments/spontaneous_organization/round3/e_scheduler/e6_core.py`
- `experiments/spontaneous_organization/round3/e_scheduler/run_study.py`
- `experiments/spontaneous_organization/round3/e_scheduler/check_e6.py`
- `experiments/spontaneous_organization/round3/e_scheduler/test_e6.py`
- `experiments/spontaneous_organization/round3/e_scheduler/data/e6_results.json`
- `experiments/spontaneous_organization/round3/e_scheduler/E6_README.md`
- `experiments/spontaneous_organization/round3/e_scheduler/E6_MANIFEST.json`
- `notes/spontaneous_organization/round3/E6_endogenous_budget_scheduling.md`
