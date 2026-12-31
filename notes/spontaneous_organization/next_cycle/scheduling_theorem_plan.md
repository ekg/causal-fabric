# Scheduling Theorem Plan — Spontaneous Organization, Round 1 Next Cycle

Status: next-cycle theorem and experiment plan (Lane B, scheduling information /
causal-history quotient). Scope: this file only; it does not modify frozen records
and claims no new theorem as established. Read-only inputs: `AGENTS.md`,
`DIRECTION.md`, `SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
`notes/spontaneous_organization/orientation.md`,
`notes/spontaneous_organization/programs/B_scheduling_team1.md`,
`notes/spontaneous_organization/programs/B_scheduling_team2.md`, Stage-1
schedule-discovery (`experiments/autonomous_organization/dialectic/stage1/`,
`.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`), and Lane B
code/results (`experiments/spontaneous_organization/lanes/b_scheduling/`).

## 0. Orientation record (AGENTS.md / DIRECTION.md)

1. **Conceptual question from `DIRECTION.md`.** Sustained, generative organization
   must be distinguished from history selected by a privileged scheduler. This plan
   asks what scheduler information, KL/control cost and causal-history weighting
   can and cannot explain about organization reachability, rarity and robustness,
   and what remains when the scheduler is endogenous.
2. **Alternatives, competing formulations, assumptions.** Apparent organization can
   be supplied by (i) conditioning on a favorable history, (ii) one of several
   inequivalent "uniform" history laws, (iii) linearization counts mistaken for
   causal histories, (iv) a target-relative fairness ranking, (v) finite-run
   exclusion of dead ends, or (vi) supplied path/cycle connectivity. We keep finite
   event worlds explicit, distinguish finite-horizon and infinite-horizon claims,
   and separate existential reachability (support), typicality (probability) and
   fairness robustness (universal over a declared fair-run class).
3. **Advance, boundary, failure.** Advance is a general baseline-relative
   information/control bound with exact equality conditions, trace-class rarity
   brackets, a finite fair-visit trichotomy with weakest-hypothesis counterexamples,
   and exact families separating the four cost notions. Boundary results are
   non-implications and exact counterexamples. Failure is conflating linearizations
   with causal histories, treating goal-conditioned probabilities as intrinsic, or
   presenting finite reachability as self-maintenance.
4. **Avoiding count/checklist progress.** Exact counts below are diagnostics and
   benchmarks, not progress measures. The conceptual output is a map from scheduler
   information/KL/control and causal-history classes to reachability, rarity,
   typicality and robustness. Theorem/test counts will not be used as success
   criteria in the next cycle.
5. **Unresolved and redirection.** Open: local implementability of trace-uniform
   laws, infinite/growing-world rates, repair-closed viability sets and external
   disturbance fairness, and homogeneous-world instances without supplied target
   predicates. This plan redirects from a six-site example to general finite/infinite
   statements and preregistered scaling/quotient experiments.

## 1. Round-1 exact starting point (provenance-preserving)

### 1.1 Stage-1 schedule discovery (read-only)

Path-6 intact initial state, disruption-free generational events: length-5
**10/80** goal words; cycle-6 **26/256**. At length 6, **all** path-6 words are
terminal without disruption: **160** total, **35** goal, **125** non-goal, **32**
endpoints × 5 words, **7** goal endpoints, and only **5** end entirely in
scaffolds. Cycle-6 length 6: **624** total, **212** goal, all terminal without
disruption. These are calibration facts about supplied path/cycle worlds, not
spontaneous-organization evidence (Stage-1 discovery note; B lane reproduction
exact).

### 1.2 Lane B exact calibration (team 1 code/data and team 2 note)

Disruption-free fixed-length / terminal laws (`P_UH` uniform word, `P_UE` uniform
enabled event, `P_US` uniform enabled site, `P_UC` uniform trace class):

| world, length | words | goal | `P_UH` | `P_UE` | `P_US` | `P_UC` | trace classes (sizes) | endpoints | goal classes |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| path, 5 | 80 | 10 | 1/8 | 1/8 | 1/8 | 1/8 | 32 (16×1,16×4) | 32 | 4 |
| path, 6 | 160 | 35 | 7/32 | 7/32 | 7/32 | 7/32 | 32 (all×5) | 32 | 7 |
| cycle, 5 | 256 | 26 | 13/128 | 13/128 | 13/128 | 9/80 | 80 (32×1,32×4,16×6) | 80 | 9 |
| cycle, 6 | 624 | 212 | 53/156 | 11/32 | 11/32 | 63/184 | 184 (64×1,80×4,40×6) | 32 | 63 |

Key exact facts: path-6 L5 has 16 singleton classes of `P_UE` mass 1/256 and 16
size-4 classes of mass 15/256 (products `[32,64,128,256]`), with 16/32 classes
having varying self-information `I`; word-level `TV(P_UE,P_UH)=7/20` and
class-level `TV(P_UE,P_UC)=7/16`. Path-6 L6 has all class masses 1/32 and all class
sizes 5, yet all 32 classes vary `I` (products `[64,128,256,512,512]`). Cycle-6 L6
classes are not in bijection with endpoints (184 vs 32) and `P_UE` class masses
take four values (56×1/128, 48×1/192, 64×1/512, 16×3/256); `TV(P_UE,P_UC)=43/184`,
`TV(P_UE,P_UH)=21/208`. `P_UE=P_US` per word on these disruption-free worlds is a
calibration coincidence, not a general identity: with six `disrupt_*` actions
enabled, n=5 word-level `TV(P_UE,P_US)≈0.208` on both graphs (exact
`203558102093/980184240000` path; `205204899973/980184240000` cycle), and
`P_US` goal rarity is far below `P_UE` (`5/629856` vs `433/2240000` path;
`13/629856` vs `13/35000` cycle).

Terminal disruption-free sandwich (path/cycle): `p=7/32`, `N_G=35`, `b_min=64`,
`c=log2 b_min=6` bits, `b_min·p=14`; cycle `p=11/32`, `N_G=212`, `b_min=512`,
`c=9`, `b_min·p=176`. Both satisfy `1≤b_min·p≤N_G`; the effective multiplicity
`N_eff=b_min·p` is 14/176, not 35/212. Forcing-intervention game: growth-only
minimum **3** controlled steps (2 fails) and full-action minimum **5** (4 fails)
at T=5 and T=6 on both graphs, while shortest existential plan is 5 events.

Full-action fairness calibration: reachable states 983 (path, 25 goal) and 1217
(cycle, 44 goal); recurrent non-goal SCCs sizes `{706,239,8,2,1,1,1}` and
`{690,239,239,2,1,1,1}`. Event-strong fairness admits avoiding SCCs of size 706/690
with explicit closed walks of length 306/246 (100/91 visited states, all 24 enabled
events fired; hashes in `data/results.json`). Gouda transition fairness excludes
those SCCs, but the 2-step prefix `disrupt_0,disrupt_2` reaches all-VAC
`[0,0,0,0,0,0]`, after which the six no-op `disrupt_i` self-loops round-robin form a
weak/strong/Gouda-fair avoiding lasso. Disruption-free non-goal terminals (125
path, 412 cycle) are not excluded by any infinite-run fairness notion.

### 1.3 What Round 1 established vs. what it did not

Established (finite, exact, calibration-scoped): selection-information/KL lower
bound and deterministic sandwich (Lane B team 1, Theorem 1); baseline inequivalence
and fairness failures (team 1); a trace quotient with exact word/trace and
enabled-event mass computations and finite absorption-information-fairness candidate
theorem with dropped-hypothesis counterexamples (team 2). Not established: general
infinite/growing statements, local implementability of trace laws, weakest-fairness
characterization outside finite full-support absorption, homogeneous-world
instances, and any physical lift. No novelty is claimed here for trace theory,
fairness/SCC theory, KL control or linear-extension counting; the next-cycle targets
are organization-specific syntheses and exact boundary families.

## 2. Framework and quantities to keep separate

For a finite event world `W=(X,x0,A,En,δ,s)` (team 2 §1.1), a declared baseline
`P0` on legal histories `H` (prefix-free fixed-length or terminal histories; later
measurable infinite histories), and organization event `G⊆H`:

- **Selection information** `I_sel(G;P0) = -log2 P0(G)` (bits), `0` iff
  `P0(G)=1`, `∞` iff `P0(G)=0`.
- **Expected KL/control cost** `C_KL(P;P0)=D_KL(P||P0)` over a declared scheduler
  class `Π` (deterministic, memoryless-state, trace-memory, finite-state, local).
  For Markov baselines the chain rule gives the expected sum of per-step KL costs
  (Todorov 2006, eq. (4)).
- **Minimal deterministic-plan self-information** `c_0(G) = min_{w∈G} -log2 P0(w)`;
  for `P0=P_E`, `c = log2 b_min` where `b(w)=∏_i |En_A(x_{i-1})|`.
- **Effective goal multiplicity** `N_eff = P0(G) / max_{w∈G} P0(w) ∈ [1,N_G]`
  (`N_G=|G|`), with the exact identity `c_0 = log2(1/P0(G)) + log2 N_eff`.
- **Forcing/intervention number** `F`: minimum controlled steps guaranteeing goal
  against an adversarial environment within a declared horizon (team 1 game DP).
- **Trace classes**: operational independence `I_W` = pairs enabled in both orders
  and commuting at every reachable state where both are enabled (Clarke et al.
  1999, §3 p. 281); traces are classes under adjacent swaps; `λ(τ)` is the number
  of legal linearizations of trace `τ` in `H`.

Every probability/rarity claim must name `P0` and the history convention; every
"bits of scheduler information" claim must name `I_sel`, `C_KL`, `c_0`, policy-code
length, or forcing number. Reachability is a support property; typicality and
fairness are stronger and baseline/fairness relative.

## 3. Theorem program for the next cycle

### T1 — Baseline-relative selection–control frontier (general; finite corollaries)

**Proposed theorem (general measurable version; finite is a special case).** Let
`P0` be a probability law on a measurable history space `(H,F)`, `G∈F`,
`p0=P0(G)∈(0,1]`. For every `P≪P0` with `P(G)=q`:

1. `D_KL(P||P0) ≥ d_2(q||p0) := q log2(q/p0) + (1-q) log2((1-q)/(1-p0))`,
   with equality iff `P = q P0(.|G) + (1-q) P0(.|G^c)`.
2. If `P(G)=1`, `D_KL(P||P0) = log2(1/p0) + D_KL(P||P0(.|G)) ≥ log2(1/p0)`,
   equality iff `P=P0(.|G)`; thus for `p0>0` the minimum expected KL
   control cost of an a.s.-organizing policy is exactly `I_sel(G;P0)` (attained
   by `P0(.|G)`).
3. **Control-budget frontier:** for budget `B≥0`,
   `sup{P(G) : P≪P0, D_KL(P||P0)≤B} = q_max(B,p0)`, the unique
   `q∈[p0,1]` solving `d_2(q||p0)=B` for `B≤log2(1/p0)`, and `1` above; attained
   by the binary mixture. Policy-class restrictions give `C_Π(G;P0) ≥ I_sel`,
   with equality in the infimum iff `P0(.|G)` is in the KL-closure of, or is
   attained in, `Π` (i.e. iff `inf_{P∈Π,P(G)=1} D_KL(P||P0(.|G))=0`); this
   separates selection cost from implementation overhead.
4. **Exact plan/multiplicity identity:** on discrete `H`,
   `c_0(G) = log2(1/P0(G)) + log2 N_eff` with `N_eff = P0(G)/max_{w∈G} P0(w)`.
   For `P0=P_E`, `P_E(w)=2^{-I(w)}`, `I(w)=Σ_i log2 |En_A(x_{i-1})|`, giving
   `log2(1/p)≤c≤log2(1/p)+log2 N_G` and `N_eff=b_min p`.
5. **Chain-rule control cost:** if `P0` has per-state kernel `U(.|x)` and `P` has
   `Q(.|x)≪U(.|x)`, then on finite histories
   `D_KL(P||P0)=E_P[Σ_t D_KL(Q(.|x_t)||U(.|x_t))]`; infinite-horizon versions
   require stated summability.
6. **Reachability/support corollary (finite full support):** `G` is reachable
   from `x0` iff `P0(G)>0` iff a finite-information deterministic policy reaches
   it iff `C_KL<∞`. Reachability is therefore law-independent across full-support
   baselines; only rarity/KL/fairness are law-relative.

*Proof strategy.* (1) data processing for the binary partition `(G,H\G)` / Gibbs
inequality (MIT 6.441 notes Theorem 2.2 p. 22; Theorem 3.5 p. 34); (2)-(4) algebra
and log-sum; (5) chain rule; (6) support. The finite rational parts can be
Lean-formalized over `ℚ` using `b_min·p` inequalities. Novelty: the KL identity is
standard (Todorov 2006; Touchette–Lloyd 2000 Theorem 2 p. 3); the organization
synthesis is the explicit frontier, policy-class refinement and `N_eff` identity.

### T2 — Causal-history quotient bounds and trace rarity

**Proposed theorem (finite event worlds).** Let `I_W` be operational independence
and `G` trace-invariant; `λ(τ)=|{w∈H:[w]=τ}|`, `M=max_τ λ(τ)`.

1. **Soundness:** every representative of a trace is legal with the same endpoint
   and goal status; traces are isomorphism classes of dependence posets
   (Mazurkiewicz 1995 eq. (1.4), Theorem 1.4.8, eq. (1.38), Proposition 1.6.3–1.6.4,
   Theorem 1.6.5). Syntactic "different sites commute" is unsound (T6 below).
2. **Word–trace bracket:** `P_T(G)/M ≤ P_W(G) ≤ M·P_T(G)`, hence
   `|log2 P_W(G) − log2 P_T(G)| ≤ log2 M` (`M≤L!`); `P_W(G)=P_T(G)` iff the
   mean `λ` on goal traces equals the mean on all traces (in particular if `λ`
   is constant on `H`, or `G` is trivial); the bracket is the general worst-case
   guarantee.
3. **Enabled-event trace mass:** with `I_min(τ)≤I(w)≤I_max(τ)` and
   `Δ(τ)=I_max(τ)−I_min(τ)`,
   `λ(τ)2^{-I_max(τ)} ≤ P_E(τ)=Σ_{w∈τ}2^{-I(w)} ≤ λ(τ)2^{-I_min(τ)}`.
   If `Δ(τ)=0` for every `τ`, `P_E(τ)=λ(τ)2^{-I(τ)}`; exact equality `P_E=P_T`
   requires `λ(τ)2^{-I(τ)}=1/|T|` for all `τ`, not merely `Δ=0`.
4. **Trace-rarity bracket:** for goal traces `Γ`, `c_Γ=min_{w∈∪Γ} I(w)`,
   `C_Γ=max_{w∈∪Γ} I(w)`, `L_G=Σ_{τ∈Γ}λ(τ)`,
   `2^{-C_Γ} ≤ P_E(G) ≤ L_G 2^{-c_Γ}`, with `|Γ|≤L_G≤M|Γ|`. Together with (2),
   this brackets trace rarity against enabled-event and word rarity through explicit
   multiplicity and within-class spread parameters. Also define the exact baseline
   distance `D_KL(P_T(.|Γ)||P_E)` where finite, to be computed in E1/E3.
5. **Representation-invariance scope:** if two encodings induce the same
   operational commutation relation on reachable enabled events, biject the
   declared history set compatibly with traces, and preserve goal membership,
   their trace posets and `P_T`/`P_W` agree; `P_E` may still differ because branch
   products `b(w)` may change. Trace class counts depend on the
   supplied independence/read footprint (Stage-1 node-colour vs edge-register
   encoding; T6), so representation invariance must be stated relative to the
   operational quotient. Computing `λ(τ)` is #P-complete in general
   (Brightwell–Winkler 1991/1992, abstract/bibliographic record; full proof not
   re-read), so `P_T` is definable but not generally locally implementable.

### T3 — Fair-schedule robustness: finite trichotomy and weakest hypotheses

**T3.1 (finite fair-visit trichotomy under Gouda transition fairness).** Let
`W=(X,x0,→)` be finite with at least one outgoing transition at each reachable
state (or handle terminals by an explicit finite-run convention), `O⊆X` a target
predicate, and GF the Gouda transition-strong fairness condition: for every
transition `(x,x')`, if `x` occurs infinitely often along a run then `(x,x')`
occurs infinitely often (Gouda 2001 p. 120; Dubois–Tixeuil 2011 Definition 5
p. 6). Then every GF-fair maximal run from `x0`:

1. **visits `O` at least once** iff no bottom SCC of `W` contained in `X\O` is
   reachable from `x0` by a path avoiding `O`;
2. **eventually stays in `O`** iff every bottom SCC of `W` reachable from `x0` is
   contained in `O`;
3. **visits `O` infinitely often** iff every bottom SCC of `W` reachable from `x0`
   intersects `O`.

*Proof.* The set `S` of states occurring infinitely often along a GF-fair run is
nonempty, closed under all transitions (GF forces every transition from a recurrent
state) and strongly connected in a finite graph, hence a bottom SCC; conversely any
reachable bottom SCC admits a GF-fair closed walk enumerating all its transitions.
If a non-goal terminal is reachable and finite maximal runs are counted fair, add
"no reachable non-goal terminal" to each clause. For absorbing `O`, clauses (2)-(3)
collapse to weak stabilization to `O` (no reachable bottom SCC outside `O`), which
recovers Gouda's Theorem 8 (finite states + weak stabilization to closed `P` ⇒
stabilizing under strong fairness, pp. 120–121). For non-closed `O`, weak
stabilization/`P_E` ever-hit does **not** imply eventual staying: a reachable bottom
SCC outside `O` reachable through `O` is the obstruction, and a closed viability
core `V⊆O` (or bottom-SCC containment) is required for level-4 persistence.

**T3.2 (rank-relative fairness; target-relative minimality).** Suppose weak
stabilization to `O` holds and let `r(x)` be the shortest-path distance to `O`
(`r=0` on `O`, `r=∞` if unreachable). Define `RF_O`: if a state `x` with `r(x)>0`
occurs infinitely often, then some transition `(x,y)` with `r(y)<r(x)` occurs
infinitely often. Then every `RF_O` run reaches `O` in finitely many steps.
`RF_O` is strictly weaker than GF (a run may ignore non-descending transitions,
e.g. self-loops, or transitions out of `O`); GF implies `RF_O` for distance rank.
Relative to this fixed ranking, any fairness predicate that admits the
closed-walk avoidance run in a positive-rank recurrent set loses sufficiency;
`RF_O` excludes exactly those runs, hence is the minimal ranking-relative
condition in this sense. Caveat: `RF_O` uses the target/ranking and is a
progress-requirement-style predicate (cf. Kwiatkowska 1989 Ch. 4, §4.1–4.2,
PDF pp. 131–140 / printed pp. 121–130, and progress requirements p. 133);
GF is the natural target-independent transition-level notion (T8 below shows
label-level strong fairness fails).

**T3.3 (typicality ↔ fair robustness in the finite full-support regime).** Let
`W` be finite, `P0` full support on enabled transitions (e.g. `P_E`), and use an
explicit terminal/stutter convention. Then:

- `P0(ever reaches O) = 1` ⇔ no bottom SCC `⊆X\O` reachable by an `O`-avoiding
  path ⇔ GF-robust ever-reach ⇔ `I_sel(ever-reach O;P0)=0`;
- `P0(eventually stays in O) = 1` ⇔ every reachable bottom SCC is contained in `O`
  ⇔ GF-robust eventual staying;
- `P0(visits O infinitely often) = 1` ⇔ every reachable bottom SCC intersects `O`
  ⇔ GF-robust recurrence.

This unifies and extends Lane B team 2's candidate Theorem 7.1 from absorbing `G`
to non-closed `O` and separates ever-reach, eventual persistence and recurrence.
The hypothesis-dropping counterexamples are in §4.

### T4 — Cost non-equivalence: KL selection, plan information, forcing number

**Proposed proposition (no universal monotone relation).** On finite event worlds
with full-support `P_E`, the four quantities `I_sel`, `C_KL`, `c_0` and `F` have
different exact behaviors. The following analytic families (proofs elementary;
small members verified by ephemeral exact-Fraction enumeration this session) give
exact separation witnesses:

- **Stutter chain `D(L,T)`:** states `0..L`; at `i<L`, `p_i:i→i+1` and
  `s_i:i→i`; state `L` absorbing. Under `P_E`, `P0(goal)=1`, so `I_sel=C_KL=0`;
  minimal plan word `p_0…p_{L-1}` has `c_0=L` bits; adversarial forcing number is
  `F=L` (environment can stutter every uncontrolled step). Thus zero selection/KL
  cost can coexist with unbounded plan info and forcing number.
- **One-shot `F1(m)`:** one state, `m` terminal events, one goal. `F=1` (controller
  must control the only step), while `I_sel=C_KL=c_0=log2 m` grows without bound.
  Thus bounded forcing number does not bound information cost.
- **Poisoned required events `T1(k)`:** `k` pairwise independent required events
  plus one conflicting poison terminal (team 2 T1). `F=k`, `I_sel=C_KL=log2(k+1)`,
  `c_0=log2((k+1)!)`, `N_eff=k!=N_G`. Thus forcing number and selection cost can
  grow together while `c_0` grows superlinearly relative to both.

Consequences to formalize: `I_sel ≤ C_KL`, `I_sel ≤ c_0`, and `F<∞` iff `G`
reachable (finite horizon), but no inequality bounds `F` by `I_sel`/`C_KL`/`c_0`
in either direction without extra structure. The control-budget frontier
`q_max(B,p0)` of T1(3) is the appropriate quantitative replacement for a naive
single "cost."

### T5 — Asymptotic rarity vs. multiplicity: exact rate identity and target conjecture

For a family `W_n` with baseline `P_{0,n}`, goal `G_n`, rarity `p_n=P_{0,n}(G_n)`,
minimal plan information `c_n`, and effective multiplicity `N_eff,n`:

```
c_n/n = ρ_n + η_n ,   ρ_n := (1/n) log2(1/p_n),  η_n := (1/n) log2 N_eff,n ≥ 0.
```

Thus `c_n/log2(1/p_n) → 1` iff `η_n/ρ_n → 0`; it is an exact identity, not a
conjecture. The open question is which regimes local families occupy. **Refined
target conjecture (not established):** for a stated family of one-site-write,
bounded-read local systems with organization rarity `p_n→0`, if the rarity rate
`ρ_n` strictly dominates the effective goal-history multiplicity rate `η_n`
(and the trace-class rate), then `c_n/log2(1/p_n)→1`; if `η_n` dominates, minimal
plan information is multiplicity-dominated. The `T1(k)` family realizes three
regimes exactly: under `P_T`, `p=2^{-k}`, `c=k`, `N_eff=1` (rarity-dominated);
under `P_E`, `p=1/(k+1)` (`ρ_k→0`), `c=log2((k+1)!)`, `N_eff=k!` (multiplicity-
dominated; `c/log2(1/p)~k log k/log k→∞`); under `P_W`, `p→1/e` (no exponential
rarity) while `c~log2(k!)→∞` (word-law artifact). The `R(L)` failure chain
(`g_i:i→i+1` vs `f_i:i→fail`) gives `P_E(goal)=2^{-L}`, `N_G=N_eff=1`, `c=L`,
`c/log2(1/p)=1`, while `P_W=P_T=1/(L+1)` has polynomial rarity: baseline choice
changes the scaling law. Readiness for unbounded/growing worlds requires stating
whether `n` is sites, events or state capacity; no infinite-volume claim is made
here.

## 4. Weakest assumptions for fair-schedule robustness

The minimal finite package supported by current evidence is:

> **Minimal package (finite full-support fair robustness).** Finite state space
> with no reachable non-goal terminal (or an explicit convention making finite
> maximal runs fair); a declared full-support baseline `P0` on enabled events;
> Gouda transition-level strong fairness (or, for reachability only, rank-relative
> `RF_O` with the target/ranking declared); and for **persistence**, containment
> of all reachable bottom SCCs in the organization set `O` (equivalently existence
> of a reachable closed viability core `V⊆O` containing all reachable bottom SCCs;
> when `O` is closed this is weak stabilization to `O`).

Necessity of each ingredient (drop one; exact witness):

| Dropped hypothesis | Exact counterexample | Consequence |
|---|---|---|
| Finiteness / recurrent state | Infinite one-shot garden (team 2 §7): states `n`, `g_n→G` or `f→n+1`, local law picks `g_n` w.p. 1/2; `P0(reach G)=1`, yet `f^ω` is Gouda-fair (no state recurs) and avoids `G` | (typical=1) ⇏ GF-robust |
| Target closure / bottom-SCC containment | `x0→g∈O→x0` deterministic: `P0(reach O)=1`, `I_sel=0`, but every run leaves `O`; full-action path/cycle goal not closed under `disrupt` (hit vs final at n=6: 275 vs 225 words path; 836 vs 706 cycle) | ever-reach ⇏ eventual persistence |
| Full support / declared baseline | T4: declare baseline deterministic policy choosing `e*` at `x0`; `P0(G)=1`, `I_sel=0`, yet Gouda-fair `f^ω` avoids `G`; or biased law hides scheduler information | zero `I_sel` not intrinsic |
| Finite-run convention | Add a reachable non-goal terminal: every infinite fair run may reach `O` while a finite maximal run fails; disruption-free path/cycle have 125/412 non-goal terminals | infinite fairness cannot exclude finite dead ends |
| Fairness granularity = GF (transition) | T3 site-fair alternating run avoids goal while `P_E` hits a.s.; T5 weak-fair `r^ω` avoids; T8 label-strong-fair run recurs `q,q'`, fires `e` at `q'` but never transition `q→G`; T4 Gouda-fair `f^ω` misses one-shot `e*` (`P_E(G)=1/2`, `I_sel=1` bit) | site/weak/label-strong/one-shot fairness insufficient |
| Sound operational independence | T6 two sites `p:=q`, `q:=p` from `(0,1)` end `(1,1)` vs `(0,0)`; syntactic "distinct sites commute" collapses endpoints | trace quotient unsound |
| Trace-invariant fairness | T7 `aabb` and `abab` are one trace ending `(0,0)` but pass through different states (`(1,1)` only in `abab`) | state-based linearization fairness not quotient-invariant |
| Target-independent vs target-relative | GF is target-independent; `RF_O` uses distance ranking; Kwiatkowska's progress-requirements critique warns that target-relative fairness can encode desired conflicts | state which fairness model is endogenous |

For self-maintaining organization (level 5), bottom-SCC containment is only a
necessary finite-state core condition: external disturbances are interventions,
not transitions of `W`; repair closure under a declared disturbance model is
Lane C's separate problem and is not assumed here.

## 5. Exact counterexamples to naive counting claims

Each item is an exact finite statement; `T1(k)`, `T2(m,n)`, `T6`, `T7`, `T8`
are from Lane B team 2; path/cycle numbers are Lane B team 1 data; `D(L,T)`,
`F1(m)`, `R(L)` are analytic families proposed for verification in E3/E5.

1. **"Word counts are causal-history counts."** `T1(k)` has goal trace count 1
   with `λ=k!` goal words; `P_T(G)=2^{-k}`, `P_E(G)=1/(k+1)`,
   `P_W(G)=1/(1+Σ_{i=1}^k1/i!)→1/e`. At `k=5`: `120` goal words out of `326`
   (`P_W=60/163≈0.3681`, `I_W≈1.442` bits), `P_T=1/32` (`I_T=5` bits), `P_E=1/6`
   (`I_E≈2.585` bits). Same world, three inequivalent rarities.
2. **"Uniform enabled sites = uniform enabled events."** `T2(m,n)`: one site with
   `m` events (one goal), one site with `n` failures gives `P_E=1/(m+n)` versus
   `P_S^en=1/(2m)`; for `(m,n)=(2,1)`, `1/3` versus `1/4` (selection bits `1.585`
   versus `2`), ratio `(m+n)/(2m)` unbounded.
3. **"Distinct sites commute."** `T6`: distinct-site read/write rules `p:=q`,
   `q:=p` from `(0,1)` yield `(1,1)` with order `a,b` and `(0,0)` with order `b,a`.
   A maximal syntactic independence quotient is unsound; independence must be
   verified by enabledness + commutativity.
4. **"Uniform word, trace and enabled-event laws agree."** Path-6 L5: all four
   goal rarities equal `1/8`, yet singleton class `P_UE=1/256`, size-4 class
   `P_UE=15/256`, `P_T=1/32`, `P_W=1/80` vs `1/20`; `TV(P_UE,P_UC)=7/16`,
   `TV(P_UE,P_UH)=7/20`. Cycle-6 L6: `P_UE=11/32`, `P_UH=53/156`, `P_UC=63/184`;
   184 trace classes vs 32 endpoints (class–endpoint bijection false).
5. **"Number of goal histories determines rarity/plan information."** Terminal
   path-6: `p=7/32`, `N_G=35`, `b_min=64`, `c=6`, `N_eff=b_min p=14`; cycle-6:
   `p=11/32`, `N_G=212`, `b_min=512`, `c=9`, `N_eff=176`. `N_eff≠N_G`, and the
   rarer path goal (`7/32 < 11/32`) has *smaller* minimal plan information (`6<9`)
   than cycle-6: minimal plan info is not monotone in rarity.
6. **"Scheduler information is one number."** `T1(2)` (W1): `I_sel=log2 3≈1.585`
   bits, goal-conditioned `C_KL=log2 3`, deterministic plan `KL=log2 6≈2.585`,
   table of 12 memoryless deterministic policies has 2 goal entries (index cost 1
   bit in that code). `D(L,T)` gives `I_sel=C_KL=0` with `c_0=L`; `F1(m)` gives
   `F=1` with `I_sel=C_KL=c_0=log2 m`.
7. **"Fairness alone forces organization."** Full-action path/cycle: all-VAC lasso
   after `disrupt_0,disrupt_2` is weak/strong/Gouda fair and avoids goal; 706/690
   event-strong-fair non-goal SCCs have closed walks of length 306/246 covering all
   24 events; Gouda SCC classification leaves only the all-VAC singleton; 125/412
   disruption-free non-goal terminals. `T3/T4/T5/T8` give finite minimal failures
   (site/weak/label/one-shot).
8. **"Fairness is a property of linearizations."** `T7`: `aabb` and `abab` are one
   trace (two independent bits, endpoint `(0,0)`); `aabb` visits
   `(1,0),(0,0),(0,1)`, `abab` visits `(1,0),(1,1),(0,1)`. Fairness referring to
   intermediate states/enablings can hold for one representative and fail for
   another; define it on the trace transition system / prefix lattice.
9. **"Enabled-event trace mass is proportional to linearization count."** Path-6
   L5: `P_E(τ)` is `1/256` for singleton classes and `15/256` for size-4 classes
   (λ ratio 4, mass ratio 15); 16/32 classes have varying `I`; `Δ(τ)>0` and
   Lemma 3.2's trace-invariant enabled-size hypothesis fails.
10. **"Trace class count equals reachable endpoint count / word count."** `T1(k)`
    has `2^k` traces vs `~e·k!` complete words and fewer endpoints; cycle-6 L6 has
    184 classes vs 32 endpoints vs 624 words; path-6 L6's 32 classes = 32 endpoints
    is a calibration coincidence.
11. **"Rarity decays exponentially under any uniform law."** `R(L)` failure chain:
    `P_E(goal)=2^{-L}` (exponential, `N_G=1`, `c=L`, `c/log2(1/p)=1`) while
    `P_W=P_T=1/(L+1)` (polynomial rarity). Baseline selection changes the rate.

## 6. Next-cycle experiments (3–5 high-value; preregistered, measurable)

All experiments are additive under next-cycle lane paths, follow
`notes/spontaneous_organization/protocol.md` (prereg, generator/measurement/
evaluator separation or explicit unblinded declaration, hashed outputs, matched
controls), treat Stage-1/path-6/cycle-6 as calibration only, and separate
generator/observer/evaluator where feasible.

### E1 — Quotient–rarity audit across graph families and representations

**Targets:** T2 (word/trace bracket, enabled-event spread, class–endpoint
non-bijection, representation scope). **Inputs:** read-only generational world
families (path, cycle, star, grid 2×3, complete/graphs from Lane D/F) at feasible
n/L; Stage-1 edge-register vs node-colour encoding; Lane A homogeneous ring/complete
pair worlds n=4,5 (exact small state spaces). **Compute:** operational independence
by enabledness+commutativity; exact trace classes, `λ` histogram, `I(w)` spread
`Δ(τ)`, `M`, goal/class/endpoint counts, `P_UH/P_UE/P_US/P_UC`, `TV` distances,
`I_sel` per law, `N_eff`. **Measurable outcomes:** (a) exact rational verification
of T2(2)-(4) on every scenario; (b) table of `(M, max Δ, #varying-I classes,
class–endpoint bijection, law-wise I_sel)`; (c) preregistered prediction: path-6
bijection and L6 class-mass coincidence are non-generic (e.g. ≥half of other
families show `Δ>0` and/or broken bijection); (d) if a cross-family relation between
trace rarity and enabled-event rarity holds, state its exponent, else report
dispersion and counterexamples. **Decision:** pass if all exact identities hold and
the non-genericity prediction is scored by evaluator; any inequality violation is
a theorem-refuting finding.

### E2 — Infinite-horizon absorption vs. fair-SCC robustness (full-action worlds)

**Targets:** T3.1/T3.3, weakest assumptions, level-3/4 boundary. **Inputs:**
read-only full-action path-6/cycle-6 reachable graphs (983/1217 states, 25/44 goal
states), plus one Lane C self-maintenance world and one small homogeneous pair
world. **Compute:** exact or certified-rational `P_UE` and `P_US` values for
ever-reach, eventually-stay-in-goal, and infinitely-often-in-goal; reachable bottom
SCCs, all reachable SCC membership/intersection; GF/WF/event-strong/site fairness
classifications; `I_sel` for each event; equalities in T3.3. **Measurable
outcomes:** exact 0/1/absorbing-vector rational probabilities or explicit
solving-certificate; a condition-vs-probability table showing each of the three
events separately; identification of exact SCCs forcing failures; whether `P_UE`
and `P_US` agree on a.s. verdict despite different finite-horizon rarities.
**Decision:** pass if T3.3 equivalences hold on all no-terminal full-support
instances; any mismatch (with finite-run/stutter convention stated) is a
counterexample to the theorem and is reported as a boundary.

### E3 — Scheduler-information frontier and cost non-equivalence

**Targets:** T1 (KL inequality, `q_max(B,p0)`, policy-class overhead, `N_eff`),
T4 separating families. **Inputs:** exact `T1(k)` (`k=2..8`), `D(L,T)`
(`L=2..8`), `F1(m)` (`m=2..10`), `R(L)`, path-6/cycle-6. **Compute:** exact rational
`p0`, `I_sel`, `C_KL` over declared policy classes (deterministic history-dependent,
deterministic memoryless, finite-state/trace-memory where definable), `c_0`,
`N_eff`, forcing number `F` via finite-horizon game DP; for `B` on a grid, exact
`q_max(B,p0)` from binary `d_2` inversion and test mixtures; enumerate empirical
maximum `P(G)` over finite policy classes. **Measurable outcomes:** exact tuple table
demonstrating all four quantities pairwise distinct (D/L/T1/F1 formulas above);
verification `D_KL ≥ d_2(q||p0)` with equality iff conditional mixture; policy-class
curves showing strict overhead when `P0(.|G)` is outside the class; pass if all
exact certificates hold and the predicted separations appear (D: `I_sel=C_KL=0`,
`c=F=L`; F1: `F=1`, `I_sel=C_KL=c=log m`; T1: `F=k`, `I_sel=log(k+1)`,
`c=log((k+1)!)`). Failure/abstain: no exact policy-class separation or frontier
attainment is found; report.

### E4 — Fairness granularity and typicality on homogeneous small worlds

**Targets:** T3.1/T3.2/T3.3, rank-relative vs GF, target-independent caveat, level-4
in homogeneous worlds. **Inputs:** Lane A homogeneous pair-event universes (ring
and complete `K_n`, `n=4,5`, declared local pair kernels), plus `T3/T4/T5/T8` and
full-action calibration; preregistered relabeling-invariant organization predicates
(e.g. non-constant spatial order / heterogeneity above a predeclared threshold, or
membership in a non-absorbing recurrent class), fixed before scoring. **Compute:**
exact finite transition graphs, reachable bottom SCCs, GF/weak/event-strong/site
fair robustness, `RF_O` with distance ranking, `P_E` a.s. verdicts, `I_sel`.
**Measurable outcomes:** counts and exact witnesses for: (i) typical a.s. but
site/weak-fair failure (measure-zero fair schedules); (ii) GF-robust ⇔ `P_E` a.s.
mismatches (should be zero in finite full-support no-terminal worlds); (iii) strict
`RF_O` weaker-than-GF witnesses; (iv) fraction of worlds whose organized predicate
is not bottom-SCC closed (level-4 persistence obstruction). **Decision:** pass if
the equivalence classes match T3.3 exactly and the target-relative `RF_O` separation
is witnessed; the experiment must report relabeling invariance and no target
encoding.

### E5 — Asymptotic rarity/multiplicity regimes (exact finite identities + scaling)

**Targets:** T5, team-1 asymptotic conjecture, level-7 readiness. **Inputs:**
analytic families `T1(k)`, `R(L)`, `D(L,T)`, `T2(m,n)`, plus exact feasible
generational path/cycle/complete/star lengths `n=5..8` (B/F code read-only) and
Lane F transfer/scaling data. **Compute:** exact sequences and rational/log
identities `c_n/n=ρ_n+η_n` with `N_eff`; `log2 N_G` vs `log2(1/p)`; word/trace/class
multiplicity rates `λ` and `Δ`; fit finite-size slopes only with stated caveats.
**Measurable outcomes:** exact regime classification table: trace-uniform `T1`
(rarity-dominated, `N_eff=1`), enabled-event `T1` (multiplicity-dominated,
`c/log2(1/p)→∞`), word-uniform `T1` (rarity does not decay), `R(L)` (`P_E`
exponential, `N_G=1`; word/trace polynomial), `T2` site/event ratio. For the
generational family report fitted slopes of `log2(1/p_n)` and `log2 N_G,n` (with
exact values and finite-n warnings, no infinite-volume claim). **Decision:** pass
if all analytic identities are exactly verified and the family classification is
unambiguous; if any tested local family shows `ρ_n>η_n` with `c_n/log2(1/p_n)→1`,
report as evidence for the refined conjecture (not a proof); conversely report
multiplicity dominance.

## 7. Prior-art ledger (evidence labels and no novelty overclaim)

Tags: **[read]** = primary text read via `fetch_content` or direct extraction this
session; **[abs/bib]** = abstract/bibliography only; **[via]** = definition read in
a primary source that attributes it; **[B]** = recorded in Lane B team notes
(prior session), not independently re-fetched here.

1. **[read]** M. G. Gouda, "The Theory of Weak Stabilization," WSS 2001, LNCS
   2194, pp. 114–123, DOI 10.1007/3-540-45438-1_8. PDF pp. 3/7 (printed pp. 116/120):
   weak stabilization requires `P` closed; strong fairness transition definition;
   Theorem 8 (finite states + weak stabilization to closed `P` ⇒ stabilizing under
   strong fairness); infinite computations, p. 115. URL:
   https://www.cs.utexas.edu/~gouda/papers/conference/The%20Theory%20of%20Weak%20Stabilization.pdf
2. **[read]** E. Todorov, "Linearly-solvable Markov decision problems," NIPS 19
   (2006), pp. 1369–1376. PDF p. 2: eq. (2) controlled probabilities, eq. (4)
   `r(i,u)=KL(p_i(u)||p_i(0))`, eq. (6) total cost. URL:
   https://proceedings.neurips.cc/paper_files/paper/2006/file/d806ca13ca3449af72a1ea5aedbed26a-Paper.pdf
3. **[read]** H. Touchette, S. Lloyd, "Information-Theoretic Limits of Control,"
   Phys. Rev. Lett. 84(6) (2000) 1156–1159, DOI 10.1103/PhysRevLett.84.1156;
   arXiv:chao-dyn/9905039 p. 3, Theorem 2 / eq. (3):
   `ΔH_closed ≤ ΔH_open + I(X;C)`. Used as control-information neighboring result,
   not as our KL path identity.
4. **[read]** A. Mazurkiewicz, "Introduction to Trace Theory," in *The Book of
   Traces* (Diekert–Rozenberg, eds.), World Scientific 1995, Ch. 1, DOI
   10.1142/9789814261456_0001. Eq. (1.4) p. 8 (trace congruence), Theorem 1.4.8
   p. 18 (traces ≅ dependence-graph monoid), eq. (1.38) p. 23 (occurrence ordering
   as intersection of representatives), Propositions 1.6.3–1.6.4 p. 24 and
   Theorem 1.6.5 p. 25 (linear extensions = representatives). PDF:
   https://www.mimuw.edu.pl/~sl/teaching/23_24/TW/LITERATURA/book-of-traces-intro.pdf
5. **[read]** E. M. Clarke, O. Grumberg, M. Minea, D. Peled, "State space reduction
   using partial order techniques," STTT 2 (1999) 279–287. §3 p. 281: independence
   = enabledness + commutativity; `n!` interleavings vs `n+1` states. PDF:
   https://www.cs.cmu.edu/~emc/papers/Papers%20In%20Refereed%20Journals/Space%20Reduction%20Using%20Partial%20Order%20Techniques.pdf
6. **[read]** S. Dubois, S. Tixeuil, "A Taxonomy of Daemons in Self-Stabilization,"
   arXiv:1110.0334v1 (2011). Definition 1 p. 4; Definitions 3–5 p. 6 (weak,
   strong, Gouda fairness); Proposition 2 p. 6: `GF ⊊ SF ⊊ WF ⊊ D`.
7. **[read]** B. Bond, L. Levine, "Abelian networks I. Foundations and examples,"
   SIAM J. Discrete Math. 30(2) (2016) 856–874, DOI 10.1137/15M1030984;
   arXiv:1309.3445. Definitions 2.1–2.2 p. 3; Lemmas 4.2–4.4 pp. 14–15 (same-count
   words, least action, halting dichotomy), Theorem 4.6 p. 15 (global abelianness),
   Lemma 4.7 p. 16. Used as the fully commutative/abelian boundary with unique
   odometer, not as the general model.
8. **[read]** M. Z. Kwiatkowska, *Fairness for Non-Interleaving Concurrency*, PhD
   thesis, University of Leicester, 1989. Ch. 2 pp. 11–26 (fairness taxonomy,
   process vs event fairness, transition vs state fairness: independent notions);
   Ch. 4 §4.1–4.2 PDF pp. 129–140 / printed pp. 119–130 (sequential event fairness
   vs trace-based fairness; why linearization fairness is inadequate; weak/strong
   event fairness definitions); p. 133 progress requirements and [Kwi88b];
   Proposition 4.3.3 PDF p. 148 (weak process fairness = admissibility; event
   fairness relation). URL:
   https://wcl.cs.rpi.edu/pilots/library/papers/consensus/1989kwiatkowskamzphd.pdf
9. **[read]** J. Beauquier, P. Blanchard, J. Burman, R. Guerraoui, "The Benefits of
   Entropy in Population Protocols," OPODIS 2015, LIPIcs 46, Article 21,
   pp. 21:1–21:15, DOI 10.4230/LIPIcs.OPODIS.2015.21. Definition 2 p. 21:4
   (`T`-random schedule, algorithmic entropy rate); Definition 5 p. 21:5;
   Proposition 7 p. 21:6: finite-state protocol solving under 1-random schedules
   solves under some `T<1`; proof via finitely many non-final SCCs. Adjacent
   scheduler-information notion (entropy rate, not KL); no claim of equivalence.
10. **[read]** MIT 6.441S16 Course Notes, Theorem 2.2 item 6 p. 22 (data-processing
    inequality) and Theorem 3.5 p. 34 (Donsker–Varadhan variational formula for
    `D(P||Q)`). **[abs/bib]** Donsker–Varadhan, Comm. Pure Appl. Math. 28(1)
    (1975) 1–47, DOI 10.1002/cpa.3160280102 (standard variational formula; full
    paper not read). **[read]** Stanford Stats 311 notes Exercise 2.12 p. 43 gives
    the same KL variational formula. Used for T1's variational/frontier proof.
11. **[abs/bib]** G. Brightwell, P. Winkler, "Counting linear extensions is
    #P-complete," STOC 1991, pp. 175–181, DOI 10.1145/103418.103441; survey
    "Counting linear extensions," Order 8(3) (1992) 225–242, DOI 10.1007/BF00383444.
    Abstract-level result and bibliographic record; full proof not re-read.
    Used for the non-local-implementability caveat for `P_T`.
12. **[abs/bib]** S. Abbes, J. Mairesse, "Uniform and Bernoulli measures on the
    boundary of trace monoids," J. Combin. Theory Ser. A 135 (2015) 201–236, DOI
    10.1016/j.jcta.2015.05.003; arXiv:1407.5879. Abstract/main theorem
    (unique uniform Bernoulli boundary measure for irreducible trace monoids).
    Context for infinite trace-level laws; not used as a theorem here.
13. **[read, partial]** Y. Yamauchi, S. Tixeuil, M. Yamashita, "Probabilistic
    Stabilization under Probabilistic Schedulers," RIMS Kôkyûroku 1799 (2012)
    103–110. p. 106 probabilistic scheduler/fairness definition; p. 107
    weak/probabilistic stabilization definitions (extracted pages read in part;
    threshold results beyond those pages not independently checked). Context for
    distribution-dependent fairness.
14. **[B]** Lane B Team 2 ledger records additional primary readings: Francez
    *Fairness* (1986) §0.2 pp. 4–6 and Ch. 2 p. 46 (finite paths fair; definitions
    attributed to Lehmann–Pnueli–Stavi 1981); Apt–Pnueli–Stavi (1984) p. 68;
    Nielsen–Plotkin–Winskel (1981); Gillespie (1977); Fatès (2014) §2.1;
    Schönfisch–de Roos (1999); Abbes (2022); Lynch–Segala–Vaandrager (2003)
    pp. 211–213; Chatterjee–Diaconis (2018) abstract/main theorem. These are
    recorded [via B] and should be re-read before any independent publication
    claim. Baier–Katoen *Principles of Model Checking* fair end-component theory
    (search lead pp. 906–915) is neighboring prior art; not fetched as primary
    here, so no theorem number is claimed from it in this plan.

**Novelty status.** No direct prior source was found (or is claimed) for the exact
organization-specific package of T1–T5. However, Gouda Theorem 8, SCC/end-component
fairness, Kwiatkowska non-interleaving fairness and progress requirements,
trace theory, KL/Gibbs variational inequalities, Todorov KL control and
Touchette–Lloyd control information are established; Beauquier et al. already
relate scheduler entropy rate to finite-state protocol solution. The contributions
proposed for next cycle are synthesis, exact organization-specific bounds and
counterexample families, and preregistered experiments, not a novelty claim.

## 8. Validation record, scope and residual risks

- **Inputs read:** files listed above; Lane B code
  (`scheduler_info.py`, `run_prototype.py`, tests) and `data/results.json`
  inspected read-only; Stage-1 `generational_organization.py`
  `scheduling_dependence_study` and discovery note read read-only.
- **Read-only checks performed this session:** exact `Fraction` extraction of
  path/cycle rarities, trace classes, theorem sandwich fields and fairness SCCs from
  `data/results.json`; ephemeral exact enumeration verifying the `T1(k)` table for
  `k=2..6` (values 5,16,65,326,1957 words; goal words 2,6,24,120,720; `P_W`, `P_T`,
  `P_E` and `N_eff=k!`); no repository file other than this plan was created or
  modified; no staged files.
- **External literature:** fetched/read URLs and page numbers in §7; search
  snippets treated only as leads; `[abs/bib]` items explicitly so labelled.
- **Scope limits:** finite calibration worlds and analytic families; no claim of
  spontaneous organization from supplied path/cycle/role/scaffold worlds; no
  infinite-volume or physical/quantum/gravity lift. `RF_O` is target-relative;
  `P_T` local implementability is open; policy-class KL infima for infinite-state
  classes require summability; terminal/finite-run conventions must be stated in
  every theorem/experiment.
- **Residual risks:** `T1(k)`/`D`/`F1`/`R` families are analytical and need exact
  code/Lean verification next cycle; `λ` computation is #P-hard generally; trace
  independence is supplied/representation-dependent; path-6/cycle-6 coincidences
  must not be generalized; some cited sources (`[B]`, `[abs/bib]`) need direct
  primary re-reading before publication.
