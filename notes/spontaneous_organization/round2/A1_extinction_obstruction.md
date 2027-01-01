# A1 — Finite extinction obstruction for the symmetric self-maintenance model

**Program:** Round 2, Program A (Persistence and extinction), task A1.
**Status:** exact finite-model results and finite-state Markov obstruction
proved and independently verified; Lean compilation deliberately deferred
(time-box steering). No physical, quantum, or gravitational claim is made.

## Orientation record (AGENTS.md)

1. **Question from `DIRECTION.md`.** Under what conditions can an organization
   maintain and develop the causal fabric necessary for its own continued
   existence? Here: when does the current symmetric local-event model, under
   uniform enabled-event selection, have an irreversible extinction class
   reachable with positive probability from every state, and therefore absorb
   almost surely?
2. **Alternatives and assumptions.** Apparent persistence can be static
   (no-decay), scheduler-selected, finite-horizon, or supported by initial
   conditions. The obstruction proved here is conditional and exact: finite
   state/action space, absorbing irreversible extinction state, enabled decay
   at every non-extinct state, and time-homogeneous uniform selection over
   enabled events. Symmetry is part of the operational model (no privileged
   site/index), not a hypothesis of the Markov absorption conclusion; it is
   not needed for the absorption theorem.
3. **Advance / boundary / failure.** Advance: a general finite-state
   absorption obstruction with explicit exact block bound and its sharpened
   rank/decay version; exhaustive verification for K4, ring C4 and tree P4
   (all states and transitions), and exact hypotheses/counterexamples.
   Boundary/failure: static no-decay worlds do not absorb; an adversarial
   scheduler can avoid extinction forever; infinite-state and time-inhomogeneous
   chains show finiteness and non-vanishing uniform probability are essential.
4. **Avoiding count/checklist progress.** Counts of states, transitions,
   checks and tests are verification scaffolding. The load-bearing content is
   the finite-state obstruction, the rank identity `dist_to_extinction = rank`,
   the explicit bound, and the failure boundaries.
5. **Unresolved.** Exact expected extinction times (not merely upper bounds),
   quasi-stationary distributions and size/geometry scaling classes, infinite
   or growing systems, and Lean formalization remain separate follow-up tasks.

## 1. Model and exact semantics

Finite symmetric model `M(n, P, L)` from Round-1 lane C (read-only comparison,
`experiments/spontaneous_organization/lanes/c_self_maintenance/c_world.py`):
node activity bits `a_i ∈ {0,1}` for `i ∈ Fin n`; edge registers `ℓ_p ∈
{0,…,L}` for a supplied potential pair set `P` of size `m`. Events (one-site
writes, every rule reads a declared local tuple):

- `decay_node_i`: `a_i = 1 → 0` (spontaneous damage);
- `decay_edge_p`: `ℓ_p > 0 → ℓ_p - 1` (spontaneous damage);
- `grow_p`: `ℓ_p = 0` and exactly one endpoint active → `ℓ_p = 1`;
- `conduct_i_to_j`: `a_i = 1`, `a_j = 0`, `ℓ_{ij} > 0` → `a_j = 1`
  (both directions for every pair);
- `renew_p`: both endpoints active and `0 < ℓ_p < L` → `ℓ_p = L`.

There are `n + 5m` actions, `2^n (L+1)^m` states; state layout and action names
match `c_world.py`. The unique state with no enabled event is
`zeroState =` all nodes inactive and all edge lifetimes zero.

**Rank.** `R(s) = (#active nodes) + Σ_p ℓ_p`, equivalently
`activeCount + edgeSum`.

## 2. The finite extinction obstruction

### Theorem (finite uniform-enabled absorption)

Let `S` be a finite state space, `A` a finite action alphabet, `enabled(s) ⊆ A`
the enabled actions at `s`, and `D ⊆ S` an absorbing extinction class. Suppose:

- (F) `S` and `A` are finite;
- (I) `D` is absorbing (no enabled transition leaves `D`);
- (A) from every state `s ∈ S` there is an enabled finite path to `D`;
- (P) at every `s ∉ D` a progress action toward `D` is enabled; under uniform
  enabled-event selection, every enabled action at `s` has probability
  `1/|enabled(s)| ≥ 1/M`, where `M = max_s |enabled(s)|` (finite).

Let `T = inf{t ≥ 0 : X_t ∈ D}` and let `L = max_s dist_enabled(s,D) ≤ |S|-1`.
Then, from every initial state whose extra path length is at most `L`,

```
P_s(T > k L) ≤ (1 - M^{-L})^k       for all k ≥ 0,
P_s(T < ∞) = 1,
E_s[T] ≤ L M^L.
```

**Proof (explicit finite-state Markov argument).** For any `s ∉ D`, choose a
shortest enabled path of length `ℓ ≤ L` to `D`. Uniform selection assigns each
edge of this path probability at least `1/M`, so the probability of following
it within `ℓ` steps is at least `M^{-ℓ} ≥ M^{-L}`. Thus from every state `s`,
`P_s(T ≤ L) ≥ M^{-L}`. Applying the Markov property at times `0, L, 2L, …` and
conditioning on non-absorption gives
`P_s(T > (k+1)L) ≤ (1 - M^{-L}) P_s(T > kL)`, hence the block bound. Since
`0 < M^{-L} ≤ 1`, the bound tends to 0, so `P_s(T < ∞) = 1`. Finally
`E_s[T] = Σ_{t≥0} P_s(T>t) ≤ L Σ_{k≥0} (1-M^{-L})^k = L M^L`. ∎

This proof is the finite-state version of the standard absorbing-chain theorem
(Grinstead–Snell Theorem 11.3; see Sources).

### Rank/decay refinement for the symmetric model

For `M(n,P,L)` and `L ≥ 1`:

1. `R(s) = 0 ⇔ s = zeroState`; `zeroState` has no enabled actions and is the
   unique state with no enabled actions (the unique absorbing state).
2. Every enabled decay event lowers `R` by exactly 1; every enabled constructive
   event (`grow`, `conduct`, `renew`) raises `R` by at least 1.
3. Every non-zero state has an enabled decay event: if some node is active,
   `decay_node_i` is enabled; otherwise some edge lifetime is positive and
   `decay_edge_p` is enabled.
4. The canonical all-active-decay word (first decay every active node, then
   decay every positive edge register to zero) is enabled at every step, has
   length exactly `R(s)`, and ends at `zeroState`. Hence `dist(s,zeroState) =
   R(s)` exactly (each event changes `R` by at least 1 in magnitude; decay
   achieves the lower bound).
5. Thus `D := max_s R(s) = n + L m` is the maximum enabled distance to
   extinction. Also `M := max_s |enabled(s)| = n + 2m` for `L ≥ 2` (achieved
   at all nodes active and all edges lifetime 1; for `L = 2` this state is the
   unique maximizer).

Taking `q = min_{s≠zero} (#enabled decay actions)/(#enabled actions)`, every
step in a block has probability at least `q` of choosing a decay action, each
decay lowers rank by 1, and after at most `D` such choices the chain is
extinct. Therefore

```
P_s(T > k D) ≤ (1 - q^D)^k,        E_s[T] ≤ D / q^D.
```

This is strictly sharper than the general `M`-bound because `q > 1/M` in the
three concrete worlds. The general accessibility bound with `|S|-1` in place
of `D` is valid but astronomically looser (e.g. K4: `|S|-1 = 11663` versus
`D = 16`).

## 3. Concrete K4 / ring / tree calculations (exact)

All three worlds use `n = 4`, `L = 2`, single-seed initial state (node 0
active, all edges zero), and full-state-space enumeration from the independent
specification, cross-checked transition-by-transition against frozen Round-1
`c_world.py`.

| world | P (m) | states | actions | D = n+Lm | M = n+2m | q | general block p | general E upper | sharp block p | sharp E upper |
|---|---|---:|---:|---:|---:|---:|---|---:|---|---:|
| `K4` | complete K4 (6) | 11664 | 34 | 16 | 16 | 1/4 | `16^-16 = 2^-64` | `16·16^16 = 2^68 = 295147905179352825856` | `4^-16 = 2^-32` | `16·4^16 = 2^36 = 68719476736` |
| `ring_C4` | ring C4 (4) | 1296 | 24 | 12 | 12 | 1/3 | `12^-12` | `12^13 = 106993205379072` | `3^-12` | `6377292` |
| `tree_P4` | path P4 (3) | 432 | 19 | 10 | 10 | 1/3 | `10^-10` | `100000000000` | `3^-10` | `590490` |

Exact exhaustive facts (same for all three; all checks true):

- all `2^n (L+1)^m` states are reachable from the single seed; the full
  transition graph reaches `zeroState` from every state;
- `R(s) = dist(s, zeroState)` for every state; max rank `D` is achieved
  uniquely at all nodes active, all edges lifetime `L`;
- every enabled decay lowers rank by exactly 1; every enabled constructive
  event raises rank; no enabled transitions leave the state space (checked
  396,576 + 31,104 + 8,208 state-action pairs; 0 mismatches against Round-1
  `c_world.py`);
- the unique all-decay word is valid and reaches zero for every state;
- `q = 1/4` for K4 (at single-active-node states), `1/3` for C4 and P4 ring/tree
  (single active interior or ring node), max-enabled `M` achieved uniquely at
  all nodes active, all edges lifetime 1 (rank 10, 8, 7 respectively).

**Initial state exact values.** Enabled actions and immediate extinction
probabilities: K4 `{decay_node_0, grow_01, grow_02, grow_03}` → `1/4`; C4
`{decay_node_0, grow_01, grow_03}` → `1/3`; P4 `{decay_node_0, grow_01}` →
`1/2`. The Round-1 K3 L=2 finite-horizon absorption values are reproduced
exactly: absorbed by `H = 1,2,3,4` are `1/3, 1/3, 5/9, 5/9`.

**Exact finite-horizon survival at `D` and `2D` (uniform selection):**

| world | absorbed by `D` | survival at `D` | survival at `2D` |
|---|---|---|---|
| K4 | `1310990931796343561166203 / 1735308291965681664000000` ≈ 0.7554801287 | `424317360169338102833797 / 1735308291965681664000000` ≈ 0.2445198713 | ≈ 0.1223235882 |
| ring C4 | `14148253783 / 17146080000` ≈ 0.8251596740 | `2997826217 / 17146080000` ≈ 0.1748403260 | ≈ 0.0636312901 |
| tree P4 | `283339 / 311040` ≈ 0.9109407150 | `27701 / 311040` ≈ 0.0890592850 | ≈ 0.0251568427 |

All exact fractions satisfy the proved inequalities (e.g. K4 survival at
`D=16` is ≈0.2445 ≤ `1 - 2^-32`). `data/raw.json` stores every exact fraction.

## 4. Hypothesis boundaries and counterexamples

| Hypothesis | Counterexample (exact) | What fails |
|---|---|---|
| (I) irreversible extinction | 2-state chain `P(1→0)=P(1→1)=P(0→1)=P(0→0)=1/2` | hitting 0 is not absorption; chain leaves extinction. |
| (A) extinction accessible | no-decay variant of the same K4/C4/P4 worlds | from active seed zero is unreachable; finite closed non-extinct absorbing classes exist: K4 1208 reachable / 38 non-extinct absorbing states; ring 116 / 5; path 22 / 1. |
| (P) uniform/positive selection | deterministic cycle `[decay_edge_01, renew_01]` from all nodes active, all edges `L=2` | enabled 2-cycle returns to start forever and never hits zero; one-period uniform probability 1/110 (K4), 1/72 (C4), 1/56 (P4), so the event of repeating forever has probability 0 under uniform selection but positive for an adversarial scheduler. |
| (F) finiteness | infinite chain on `ℕ`: `k → 0` with probability `2^{-(k+2)}`, else `k+1` | extinction accessible in one step from every state, but `P_0(T=∞) = ∏_{k≥0}(1−2^{-(k+2)}) ≥ 1−Σ_{k≥0}2^{-(k+2)} = 1/2 > 0`. |
| time-homogeneous positive lower bound | selection probability `2^{-(t+1)}` for the sole decay event at time `t` | positive probability of never decaying is `∏_{t≥1}(1−2^{-t}) ≥ 1/2`; stated in note only as an additional boundary. |

**Symmetry note.** The finite absorption theorem does not require
`S_n`/`Aut(P)` equivariance. Symmetry is a property of the Lane-C model
specification (no privileged node or index direction); the theorem applies to
any finite model satisfying F/I/A/P. The concrete worlds retain their declared
supplied potential covariance: K4 is `S4`-symmetric, C4 is `D4`-symmetric and
P4 only reflection-symmetric; the extinction obstruction is independent of
that difference.

## 5. Exact verification and files

Workspace:
`experiments/spontaneous_organization/round2/a_persistence_and_extinction/`.

- `extinction_model.py` — independent finite-state specification (`Act`,
  `SymmetricModel`, rank, enabled/step, full enumeration, canonical all-decay
  word); read-only import of Round-1 `c_world.py` for transition cross-check.
- `extinction_theory.py` — exact analysis, reverse/forward BFS, exact Fraction
  survival DP, bound arithmetic, counterexamples.
- `build_study.py` — produces `data/raw.json` and `data/results.json`
  (`status: "pass"`).
- `verify_study.py` — independent recomputation: **VERIFY PASS: 144 exact
  checks, 0 errors** (no call to `analyze_model`/`build`).
- `test_extinction.py` — exact contract tests (pytest).
- `LEAN_READY_STATEMENTS.md` — Lean-ready statements and remaining formal
  obligations; **not compiled** (time-box).
- `data/raw.json`, `data/results.json` — full exact data and concise summary.

Commands run from the workspace directory (all exact integer/Fraction
arithmetic; no sampling):

```
python build_study.py          # status pass
python verify_study.py         # VERIFY PASS: 144 exact checks, 0 errors
python -m pytest -q test_extinction.py
```

## 6. Primary-source literature evidence

Snippets were leads only; the following statements were read from the supplied
primary pages via `fetch_content`:

- **Charles M. Grinstead and J. Laurie Snell, *Introduction to Probability*
  (2nd rev. ed., American Mathematical Society, 1997).** Chapter 11 "Markov
  Chains", §11.2 "Absorbing Markov Chains".
  URL: `https://chance.dartmouth.edu/teaching_aids/books_articles/probability_book/Chapter11.pdf`
  (also `https://natanaso.github.io/ece276b2024/ref/Grinstead-Snell-Ch11.pdf`).
  - Definition 11.1, printed p. 416: absorbing state and absorbing Markov chain
    (every state can reach an absorbing state).
  - Theorem 11.3, printed pp. 417–418: "In an absorbing Markov chain, the
    probability that the process will be absorbed is 1 (i.e., `Q^n → 0` as
    `n → ∞`)." Proof minimum-steps `m_j`, `p_j<1`, `m`, `p` block argument.
  - Theorem 11.4, printed p. 418: fundamental matrix `N=(I-Q)^{-1} =
    I+Q+Q^2+…`; expected visits.
  - Theorem 11.5, printed pp. 419–420: expected time `t = N c`.
  This is the direct standard antecedent of the block bound proved above; our
  proof explicitly supplies the finite `M^{-L}` and rank/decay bounds.
- **J. R. Norris, *Markov Chains* (Cambridge University Press, 1997).**
  URL: `https://cape.fcfm.buap.mx/jdzf/cursos/procesos/libros/norris.pdf`.
  - Theorem 1.3.2, printed p. 13: hitting probabilities are the minimal
    nonnegative solution of the first-step equations.
  - Theorem 1.5.5, printed p. 27: every recurrent class is closed.
  - Theorem 1.5.6, printed p. 27: every finite closed class is recurrent.
  - Exercise 1.2.2, printed p. 12: every transition matrix on a finite state
    space has at least one closed communicating class.
  These support the finite-state graph/absorption argument.
- **John G. Kemeny and J. Laurie Snell, *Finite Markov Chains* (Van Nostrand,
  1960; Springer reprint 1983).** Chapter III "Absorbing Markov Chains",
  §§3.1–3.3, printed pp. 43–55 (table of contents and publisher metadata
  inspected; full PDF not read). URL:
  `https://math.pku.edu.cn/teachers/yaoy/Fall2011/Kemeny-Snell1976.pdf`.
  Historical standard reference for the fundamental matrix; not used as a
  load-bearing exact quotation here.
- **J. N. Darroch and E. Seneta, "On quasi-stationary distributions in absorbing
  discrete-time finite Markov chains," *Journal of Applied Probability*
  2(1):88–100 (1965).** DOI: `10.2307/3211876`. Abstract-level only; full PDF
  retrieval failed. Relevant follow-up for conditional-on-survival
  distributions, not used for any A1 claim.
- **Jean-Christophe Mourrat, "Phase transition of the contact process on
  Galton–Watson trees" (notes).** URL:
  `https://perso.ens-lyon.fr/jean-christophe.mourrat/contact_reg.pdf`, p. 2:
  "for finite graphs, there is no question of survival or extinction: if G is
  finite, the infection almost surely disappears in finite time." Neighboring
  finite-graph extinction instance; the present theorem gives an explicit
  model-specific bound.
- Optional pedagogical cross-check: **Ocone, MATH 338 course notes, Chapter 4
  "Discrete-time Markov Chains and Applications to Population Genetics",
  Theorem 5, pp. 41–42**, Rutgers URL
  `https://sites.math.rutgers.edu/~jcg219/courses/spring2019/math338/resources/book/Chapter4.pdf`
  states finite-chain eventual hitting of absorbing states with probability 1
  and explicitly notes the finite-state assumption is vital.
- For the model's conceptual lineage (autopoiesis, chemical self-maintenance,
  RAF closure), the Round-1 lane-C `LITERATURE.md` records full-text reads of
  Varela–Maturana–Uribe 1974, McMullin–Varela 1997, Fontana–Buss 1994,
  Dittrich–Speroni di Fenizio 2007, Hordijk–Hein–Steel 2010 and
  Ruiz-Mirazo–Moreno 2004; no new novelty is claimed for the decay/closure
  mechanism itself.

## 7. Scope, residuals, and open items

- **Proved/verified:** the finite-state absorption obstruction, the exact
  rank/decay identities and bound, all-state exact checks for K4/C4/P4, exact
  finite-horizon survival at `D` and `2D`, and the hypothesis counterexamples.
- **Not claimed:** novelty of the general Markov absorption theorem (it is
  standard); exact expected extinction times (only explicit upper bounds and
  exact finite-horizon distributions are verified); quasi-stationary
  distributions; scaling of extinction times with `n`, `L` or topology;
  infinite/growing-system persistence; any physical/quantum/gravity lift.
- **Residual risks:** (i) the exact numerical verification is finite
  (`n=4, L=2`, three potential sets); `K3` only checks Round-1 finite-horizon
  data; (ii) the sharp `M=n+2m` and exact `q` values (`1/4, 1/3, 1/3`) are
  exhaustively checked for these worlds, not yet proved generically in Lean;
  (iii) bounds are
  explicit but loose relative to actual survival (~0.24 at `D` for K4 while
  `1-2^-32`); (iv) Lean statements are not compiled; (v) `results.json` decimal
  fields are approximations; exact fractions/integers are authoritative.
