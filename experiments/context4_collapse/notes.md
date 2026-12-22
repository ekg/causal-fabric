# Round 4 lane 1 — Response-equality collapse of exact realization cost

**Status labels:** proved, independently reproduced, numerically supported,
conjectural, refuted. All computations in `experiments/context4_collapse/`
are exact integer/rational table computations; no floating point, SVD, or
approximation is used. Claims are in `experiments/context4_collapse/claims.tsv`;
machine-readable outputs are in `experiments/context4_collapse/results.json`.

## 0. Answer in one paragraph

For a fixed declaration (interface, environment, observation map, initial
sets, horizon, cost unit) and any **intrinsic** replacement class — a class of
replacement machines whose membership does not depend on `R` — the exact
minimum state count and minimum persistent bits are functions of the
`E`-restricted response profile alone. Therefore two regions with identical
response functions on all declared allowed environment traces, initial states,
and observations have identical exact realization cost for the same intrinsic
replacement class, in both finite-horizon layered and stationary modes
(Theorem 1). This is not a new Myhill–Nerode theorem; it is the feasible-set
invariance that makes `C(R|E)` a property of the declared response relation.
The collapse **fails** when any of the following is true, and each has an exact
finite witness below:

1. the replacement class is **relative to `R`** such as a quotient/homomorphic
   image of `R` (unobserved ports or partial observation can leave
   response-equal regions with different `C_quot`);
2. the declared response comparison omits an allowed initial state, omits an
   allowed environment initial state, or changes the initial set (fixed versus
   varying initial set);
3. exact finite-horizon response equality is used to infer stationary cost, or
   layered free-clock cost is compared with stationary cost;
4. distributional equality under a fixed input law is used as a substitute for
   exact pointwise response equality;
5. partial-observation/don't-care semantics or exact full-interface
   realization cost is confused with the declared `E`-restricted response
   class;
6. encoder/initial-map table bits or declaration-size-dependent accounting is
   conflated with replacement state count/persistent bits.

## 1. Formal setup

Reuse the Round-3 finite deterministic model
(`experiments/contextual_theory/model.py`):

- Region `R = (S, A, B, delta, lambda, S0)`, a finite deterministic Mealy
  machine with finite nonempty `S, A, B`, nonempty `S0 subseteq S`.
- Environment `E = (Q, I, O, eta, omega, nu, Q0)`, deterministic and strictly
  causal:
  `a = omega(q,i)`, `b = lambda(s,a)`, `o = nu(q,i,b)`,
  `q' = eta(q,i,b)`.
- Coupled product `M = R otimes E` has state set `S x Q`, initial set
  `S0 x Q0`, external inputs `I`, external outputs `O`, transition/output
  obtained by the one-step equations above.

For `h in N union {infinity}`, let `rho^h_R(s0,q0): I^{<=h} -> O^{<=h}` map an
external input word to the resulting external output word from product state
`(s0,q0)`. For finite `h` this is exactly the rooted response tree; for
`h = infinity` equality of all finite output words is exact for finite Mealy
machines (Round 3 Theorem 2).

**Declaration `D`.** A declaration fixes `(A, B, E, S0, Q0, h, nu, class
Rcls, cost functional mu)` where `Rcls` is a class of candidate replacement
machines/layered transducers with interface `A, B`.

**Unindexed response profile.** Define

```
P_h(R, E) = { ( rho^h_R(s0,q0) )_{q0 in Q0} : s0 in S0 }.
```

Each element is a vector over the declared `Q0` ordering; duplicate identical
vectors from different `s0` are collapsed in the set. The product tree/Mealy
key in `collapse.py::response_profile` represents these vectors exactly. If
`S0` is indexed by fixed labels (for example training/encoder indices), an
indexed profile records the vector per `s0`; `P_h` is its image set. The
difference matters only if initial-map table cost or initial-state weighting is
charged (Section 2.7, Section 4).

**Replacement validity in `E`** (Round 3 §2.3). A candidate `R'` is valid from
initial map `rho0: S0 -> Init(R')` iff for every `s0 in S0`, `q0 in Q0`, and
external word `w` with `|w| <= h` (or all finite `w` when `h = infinity`),

```
out_{R' otimes E}(rho0(s0), q0, w)
  = out_{R otimes E}(s0, q0, w).
```

A candidate is valid in `E` if some such `rho0` exists.

**Cost units.** `states` is the number of replacement states reachable in the
coupled product from the declared initial map; `persistent_bits =
ceil(log2(states))` (0 when `states <= 1`). In free-clock layered mode with
horizon `T`, layer-`t` replacement state counts `n_t` are counted under words
of length exactly `t` from the initial map, and `persistent_bits =
ceil(log2 max_t n_t)`. Table state count `sum_t n_t` is reported separately.
Encoder/initial-map tables are not included in these units.

**Intrinsic versus relative class.** A replacement class `Rcls` is *intrinsic*
if membership of a candidate machine depends only on its own table/interface
(and fixed declaration alphabets), not on `R`'s internal state set,
transition table, output labels beyond the interface, or tensor network.
Examples: all deterministic Mealy machines, all machines with at most `k`
states, all affine/linear machines over a fixed field, all layered transducers
with a given layer budget. Quotients/homomorphic images of `R`, and local
rewrites tied to `R`'s original state/tensor factorization, are *relative*
classes.

## 2. Theorems and proofs

### Theorem 1 (Response-equality collapse for intrinsic replacement classes)

Fix a declaration `D` and an intrinsic replacement class `Rcls`. For finite
horizon `T` let candidates be layered transducers of horizon `T` (or
stationary machines restricted to `<= T` words); for `h = infinity` let
candidates be stationary deterministic Mealy machines. Let the validity set be

```
Val_D(R) = { R' in Rcls : R' is valid for R in E at horizon h }.
```

Then:

1. `Val_D(R) = { R' in Rcls : P_h(R,E) subseteq V_h(R',E) }`, where
   `V_h(R',E) = { ( key_h(R' otimes E, (u,q0)) )_{q0 in Q0} :
   u in Init(R') }` and `key_h` is the exact rooted response tree (finite
   `h`) or rooted Mealy behavior (infinite `h`).
2. Hence `Val_D(R)` depends on `R` only through `P_h(R,E)`.
3. Consequently, if `P_h(R1,E) = P_h(R2,E)`, then for every intrinsic class
   `Rcls` and every cost functional `mu` depending only on the candidate
   machine (in particular minimum replacement state count, minimum persistent
   bits, minimum table states, and the vector of per-layer reachable counts in
   layered mode), the minimum of `mu` over `Val_D(R1)` equals the minimum over
   `Val_D(R2)`. In particular the exact realization costs are equal.

**Proof.** Fix a candidate `R'`. For each candidate initial state
`u in Init(R')`, let `v'(u)` be the vector of rooted external behaviors of
`(u, q0)` over `q0 in Q0`.

- Direction `Val_D(R) subseteq ...`: let `rho0: S0 -> Init(R')` witness
  validity. For any `s0 in S0`, set `u = rho0(s0)`. Validity from all
  `(s0,q0)` says the vector `v'(u)` equals the vector
  `(rho^h_R(s0,q0))_{q0 in Q0}`, which is an element of `P_h(R,E)`. Therefore
  every element of `P_h(R,E)` occurs as some `v'(u)`.
- Conversely, if `P_h(R,E) subseteq {v'(u) : u in Init(R')}`, choose for each
  `s0 in S0` a candidate state `u(s0)` with `v'(u(s0))` equal to the vector
  of `s0`. Set `rho0(s0) = u(s0)`. Then for every `q0` and word `w` the
  external output words agree by definition of the vector keys; so `rho0`
  witnesses validity. If two `s0` have identical vectors they may share one
  `u`, so the unindexed set condition is exact.

Thus feasibility of a candidate table/transducer depends on `R` only through
the set `P_h(R,E)`, proving (1) and (2). For (3), the same feasible subset of
`Rcls` is being minimized; equality of the minima follows for any candidate-only
cost. In layered mode, `V_h` uses layer-0 states of the candidate and exact
horizon-`h` trees, and a layered candidate is valid iff every vector of
`P_h(R,E)` is realized by some layer-0 state; the same argument applies. ∎

**Exact finite verification.** `checker.py::exhaustive_scan` enumerates all
`256` deterministic two-state Mealy tables over `A=B={0,1}` with all three
nonempty initial sets (`768` region declarations), in three singleton
environments (`E_full`, `E_fixed0_observe`, `E_empty_fixed0`), and at horizons
`stationary, T=1, T=2`. Grouping by exact profile set yields **0 cost
violations** across all `3 * 768` region-environment instances and all three
horizons (table in Section 3.4). This is finite confirmation, not a substitute
for the proof.

### Theorem 2 (Quotient-of-`R` collapse needs full-interface response equality)

The class of stationary Mealy quotients of `R` (partitions of `R`'s state set
satisfying `lambda(s,a)=lambda(s',a)` and
`delta(s,a) ~ delta(s',a)` for every interface input `a`) is **relative** to
`R`: membership and validity depend on the full interface behavior of `R`,
including inputs/outputs that `E` never emits or observes. Therefore

> `P_h(R1,E) = P_h(R2,E)` does **not** imply
> `C_quot(R1|E) = C_quot(R2|E)` in general.

**Exact witnesses.** All three pairs below have identical `E`-restricted
profiles and identical exact arbitrary-replacement cost, but different minimal
quotient costs (Section 3 table):

- `R_parity2` vs `R_parity4` under `E_parity_coarse_single`:
  `C_arb = 1 = 1` bit (2 residual parity classes), `C_quot = 1` vs `2` bits
  (`2` vs `4` full-interface states).
- `R_const0_1state` vs `R_toggle_unusedport` under `E_empty_fixed0`:
  `C_arb = 0 = 0` bits, `C_quot = 0` vs `1` bit (state distinction only on the
  unobserved interface input `a=1` / hidden output).
- `R_const0_1state` vs `R_toggle_visible` under `E_phase_mask`:
  `C_arb = 0 = 0` bits, `C_quot = 0` vs `1` bit (states distinguished by
  outputs hidden at the masked phase).

**Sufficient condition restoring quotient collapse.** If the declaration is
*interface-testing*, meaning that equality of `E`-restricted response from all
declared initials implies equality of the full interface response function on
all interface input words, then `R1` and `R2` have the same canonical minimal
Mealy machine up to isomorphism. The coarsest full-interface congruence is
canonical, any quotient is a refinement of it and has at least as many
reachable quotient classes, and under `E` the interface output trajectories
(hence environment trajectories) of `R1` and `R2` coincide for corresponding
initial/external words, so the set of minimal-quotient states reachable in the
coupled product is identical. Hence `C_quot(R1|E) = C_quot(R2|E)`.

A concrete sufficient hypothesis is Round 3 Theorem 6: `E` feedback-free
(`eta(q,i,b)=eta0(q,i)`), interface-complete (every interface input is
emittable from every reachable `q`), and output-faithful
(`b -> nu(q,i,b)` injective). Under these, every interface input word is
realizable by an external word and the interface output trace is recoverable
from the external observation trace, so `E`-response equality implies full
interface response equality. The full singleton context `E_full` trivially
satisfies this: in the exhaustive scan its `768` region declarations form
`244` response groups with **0 quotient-cost violations**.

This condition is sufficient, not claimed necessary; weaker contexts may still
determine the reachable quotient count, but coverage of all such contexts is
not classified here.

### Theorem 3 (Finite horizon versus stationary)

1. If `P_T(R1,E) = P_T(R2,E)` for a fixed finite horizon `T`, then for every
   intrinsic class the minimum layered replacement counts, persistent bits, and
   table states at horizon `T` are equal (Theorem 1 with `h=T`).
2. If `P_infinity(R1,E) = P_infinity(R2,E)`, then for every finite `T` the
   restrictions of the response functions agree, so all finite-horizon layered
   minima agree and the stationary minimum agrees.
3. The converses fail in two distinct ways:
   - **Finite-horizon equality does not determine stationary cost.**
     `R_const0_1state` and `R_delay2` under `E_full` have identical exact
     responses for words of length `<= 2` (`P_1, P_2` equal) and equal layered
     `T=2` counts `[1,1,1]` / `0` bits, but at `T=3` responses differ and the
     exact stationary costs are `1` state / `0` bits versus `3` states / `2`
     bits.
   - **Layered free-clock cost can be strictly below stationary cost for the
     same region and full response.** For `R_delay2`, every layer under any
     horizon is a singleton reachable set (`[1,1,...]`, `0` bits), while the
     stationary minimal machine has `3` states (`2` bits), because the free
     clock/layer transition can encode the time phase. This is a cost-convention
     difference, not a collapse counterexample.

### Theorem 4 (Initial sets: fixed declaration versus varying/hidden initial states)

The collapse theorem is stated for a fixed declared `(S0, Q0)` and response
profile `P_h(R,E)` over all pairs in `S0 x Q0`.

- **Fixed `S0={0}`.** `R_const0_1state` and `R_two_consts` (states `0,1` with
  constant outputs `0,1`, self-loops, declared initial `{0}`) have identical
  response profiles and exact `C_arb = 0` bits; state `1` is unreachable under
  the declared initial set, so it does not add replacement cost.
- **Varying initial set (all states allowed initial).** For
  `R_two_consts` with initial set `{0,1}`, the profile set has two distinct
  vectors (`0,0,...` and `1,1,...`), so `P_infinity` differs from
  `R_const0_1state`; exact stationary cost is `2` states / `1` bit, and
  layered `T=1` counts are `[2,1]` / `1` bit versus `[1,1]` / `0` bits.
  The quotient cost also rises from `0` (fixed `{0}`, only state `0` reachable
  in `E`) to `1` bit (varying, both states reachable and full outputs differ).
- **Hidden environment initial state.** In `E_multi_init`, `Q0={q0,q1}`, q0
  emits `a=0` and observes `b`, q1 emits `a=1` and observes `b`.
  `R_const0_1state` and `R_delayed_switch` have identical responses from `q0`
  only, but differ from `q1` (`0,0,...` vs `0,1,1,...`). Under the full
  declared `Q0`, exact arbitrary cost is `0` bits (one valid 1-state output map
  `a->0`) versus `1` bit: the exhaustive one-state search finds no valid
  1-state replacement for `R_delayed_switch`; `R_delayed_switch` itself is a
  valid 2-state replacement with both states reachable (`2` states / `1` bit),
  and bounded exhaustive search over all tables of size `<=2` confirms minimum
  `2` states / `1` bit (`12` feasible tables vs `57` for the constant region).

Thus equal responses on a *subset* of declared initial pairs do not determine
cost; adding a declared initial state adds required response vectors. If
initial states are indexed and encoder/initial-map table bits are charged, the
multiplicity of initial states also matters, which is why Section 4 records
indexed versus unindexed profiles separately.

### Theorem 5 (Observed interface, partial observation, don't-care)

The deterministic observation map `nu` is part of the declaration. If `nu`
ignores `b` at some environment states (masked phases, constant/coarse output
maps) or `E` never emits an interface input, those distinctions are absent
from `P_h(R,E)`. Theorem 1 still holds for the declared response class and any
intrinsic replacement class: the feasible replacement set is determined by the
observed response. What fails is any claim about costs defined relative to more
information than the declared response:

- **Quotient-of-`R`** uses full interface outputs on all interface inputs; the
  parity-coarse and masked-phase/unobserved-port pairs show `C_quot` can differ
  even when `P_h` and `C_arb` agree (Theorem 2).
- **Exact full-interface realization cost** is not determined by a masked
  observation. In the phase-mask pair `R_const0` vs `R_toggle_visible`, the
  external response is constant `0` for both and exact `C_arb = 0` bits for
  both (one-state `a->0` map valid; all `47` feasible tables of size `<=2`
  coincide), but the exact full-interface (`E_full`) costs are `0` vs `1` bit
  (`1` vs `2` states). Charging full-interface realization while comparing only
  masked behavior therefore violates collapse.
- **Don't-care semantics.** Modeling a don't-care output position as an
  observation map that ignores `b` there keeps the specification inside the
  declared total environment and preserves Theorem 1 for intrinsic classes.
  A genuinely partial/closed-cover validity relation (replacement only has to
  cover specified rows/transitions, with multiple or non-unique minimal closed
  covers) is a different problem; Round 3/lane 2 documents that minimum
  closed-cover minimization need not be a quotient and can be NP-hard. No
  universal quotient-optimality claim is made for that semantics here.
- **Observed-interface sufficiency.** Under Round 3 Theorem 6 conditions
  (feedback-free, interface-complete, output-faithful observation), observed
  response equality recovers full interface response equality and hence
  quotient collapse; `E_full` satisfies these and the exhaustive scan reports
  no quotient violations there.

### Theorem 6 (Pointwise exact versus distributional equality)

1. **Forward transfer.** If two regions have identical indexed pointwise
   responses from every declared initial pair for all words of length `<= h`,
   then for every common probability law on external input words and every
   finite `n <= h`, the output-word distributions agree exactly (and likewise
   for any common weighting over initial indices). Therefore an intrinsic-class
   collapse statement posed in terms of equality of these distributions for a
   fixed law follows *if* exact pointwise equality holds pointwise. Note that
   unindexed set equality `P_h(R1,E)=P_h(R2,E)` alone does not imply
   distributional equality if initial-state weights differ.
2. **Converse false.** Distributional equality under a fixed law does not
   imply pointwise response equality or equal exact cost. Under `E_full` with
   external inputs `I={0,1}` and the uniform iid fair input law:
   - `R_not_a` (one state, outputs `1` on input `0`, `0` on input `1`) has
     `y_t = 1 XOR a_t`;
   - `R_parity_accumulate` (two states, `delta(s,a)=s XOR a`,
     `lambda(s,a)=s XOR a`) starting at `0` has
     `y_t = a_1 XOR ... XOR a_t`.
   Both maps from input word to output word are triangular bijections, so the
   output word is uniform on `{0,1}^n` for both regions and every length `n`.
   Exact `Fraction` computation verifies support sizes `2,4,8,16`, uniformity,
   and total variation `0` for lengths `1..4`. Yet the exact pointwise
   responses differ (e.g. word `00`: `11` vs `00`), and exact stationary
   arbitrary costs are `1` state / `0` bits versus `2` states / `1` bit. Thus
   distributional response equality is strictly weaker than the hypothesis of
   Theorem 1 and cannot support the exact cost collapse. A distributionally
   defined contextual cost problem is a different (possibly cheaper) notion:
   a one-state machine can match the uniform distribution here.

### Theorem 7 (Restricted replacement classes and accounting caveat)

- **Intrinsic restricted classes collapse.** For any class `Rcls` whose
  membership is independent of `R`, `Val_D(R)` depends only on `P_h(R,E)` by
  the proof of Theorem 1; hence bounded-state, affine/linear, structured
  (fixed-sparsity) deterministic classes all collapse across response-equal
  regions. Finite evidence: for the masked-phase pair (`Q=2`) and the
  unobserved-port pair (`Q=1`), exhaustive enumeration of all deterministic
  tables with `n <= 2` states gives identical feasible table sets (`47` tables
  each for phase mask; same signatures for unobserved port) and identical
  minimum costs.
- **Relative classes can fail.** Quotients of `R` are the paradigm
  (Theorem 2 and the three fixtures). Any class constrained by `R`'s internal
  representation (homomorphic images, local edits of `R`'s transition table,
  local tensor rewrites tied to `R`'s original tensor network) is not covered
  by Theorem 1; response equality must be strengthened or the class analyzed
  separately. In the linear/tensor setting, Round 3's unrestricted theorem
  `min rank(S) = rank(W T|_U)` depends only on the restricted map `W T|_U`, so
  intrinsic restricted linear/tensor classes (for example a fixed diagonal or
  fixed block pattern) inherit collapse across response-equal regions; strict
  gaps between constrained and unrestricted ranks for the *same* blocked map
  are lane-5 scope and do not contradict this (they compare classes, not two
  response-equal behaviors).
- **Accounting caveat.** Theorem 1 gives equality of minimum candidate state
  counts/persistent bits and candidate-only table costs. If encoder bits,
  initial-map tables, or interface/transition table bits are charged and depend
  on the declared `|S0|` or `|Q0|`, then two declarations with different
  initial-set sizes can have different total storage even when their unindexed
  response sets match; use indexed response equality or report total encoded
  bits separately (Round 3 §4/§5 lane-5 accounting already showed verdict
  flips when encoder tables are counted).

## 3. Exact fixtures and results

All fixture tables are in `fixtures.py` and serialized in
`results.json::fixture_tables`; all values below are reproduced by
`python3 -m experiments.context4_collapse.checker` and
`tests/test_context4_collapse.py`.

### 3.1 Regions and environments

| name | states / interface | definition |
|---|---|---|
| `R_const0_1state` | 1 state, `A=B={0,1}` | output `0` on both inputs, self-loop, initial `{0}` |
| `R_toggle_unusedport` | 2 states, `A=B={0,1}` | `a=0`: toggle, output `0`; `a=1`: stay, output `s` |
| `R_toggle_visible` | 2 states, `A=B={0,1}` | any `a`: toggle, output `s`, initial `{0}` |
| `R_parity2` | 2 states, `A={0}`, `B={0,1,2,3}` | `0->1->0`, output `s`, initial `{0}` |
| `R_parity4` | 4 states, `A={0}`, `B={0,1,2,3}` | cycle `0->1->2->3->0`, output `s`, initial `{0}` |
| `R_two_consts` | 2 states, `A=B={0,1}` | self-loops, output `s`, declared initial `{0}` (varying: `{0,1}`) |
| `R_delayed_switch` | 2 states, `A=B={0,1}` | `a=0`: stay `0` out `0`; `a=1`: `0->1` out `0`; state `1` out `1`, initial `{0}` |
| `R_delay2` | 3 states, `A=B={0,1}` | chain `0->1->2->2`, outputs `0,0,1`, initial `{0}` |
| `R_not_a` | 1 state, `A=B={0,1}` | output `1` on input `0`, `0` on input `1` |
| `R_parity_accumulate` | 2 states, `A=B={0,1}` | `delta(s,a)=s XOR a`, `lambda(s,a)=s XOR a`, initial `{0}` |

| environment | definition |
|---|---|
| `E_empty_fixed0` | `Q={0}`, `I={0}`, `O={0}`, emits `a=0`, observation constant `0`, self-loop |
| `E_full` | `Q={0}`, `I=A={0,1}`, `O=B={0,1}`, `a=i`, observation `b`, self-loop |
| `E_phase_mask` | `Q={0,1}` toggling every step; `omega(q,i)=i`; at `q=0` observe `b`; at `q=1` observe constant `0`; initial `q=0` |
| `E_parity_coarse_single` | `Q={0}`, `I={0}`, `A={0}`, `B={0,1,2,3}`, `O={0,1}`, emits `a=0`, observation `b mod 2` |
| `E_multi_init` | `Q={q0,q1}` both initial, `I={0}`, `A={0,1}`, `B={0,1}`; `q0` emits `a=0`, `q1` emits `a=1`, both observe `b`, stay |

### 3.2 Main exact values

| pair / env | `P_h` equal (stationary, T) | `C_arb` stationary R1 / R2 | `C_arb` layered T | `C_quot` stationary R1 / R2 | full-interface C R1 / R2 |
|---|---|---|---|---|---|
| `parity2` vs `parity4`, `E_parity_coarse_single` | Yes (all, T=1,2,3) | `2 st / 1 bit` / `2 st / 1 bit` | `0 bits` both (T=1,2,3; `[1,..,1]`) | `2 st / 1 bit` / `4 st / 2 bits` | `1 bit` / `2 bits` |
| `const0` vs `toggle_unusedport`, `E_empty_fixed0` | Yes (all, T=1,2) | `1 st / 0 bits` / `1 st / 0 bits` | `0 bits` both | `1 st / 0 bits` / `2 st / 1 bit` | `0 bits` / `1 bit` |
| `const0` vs `toggle_visible`, `E_phase_mask` | Yes (all, T=1,2,3) | `1 st / 0 bits` / `1 st / 0 bits` (one-state map `0` valid both) | bounded `<=2`: feasible tables identical, `47` each, min `0 bits` | `1 st / 0 bits` / `2 st / 1 bit` | `0 bits` / `1 bit` |
| `const0` vs `delayed_switch`, `E_multi_init` | **No** under full `Q0`; Yes from `q0` only | `1 st / 0 bits` / `2 st / 1 bit` (one-state none for R2; identity valid, bounded `<=2` min `2 st`) | not claimed (multi-`Q` exact formula open) | not reported (stationary full-Q0 arbitrary separation suffices) | differs |
| `const0` vs `two_consts` fixed `{0}`, `E_full` | Yes (all, T=1,2) | `1 st / 0 bits` / `1 st / 0 bits` | `[1,1]` / `[1,1]`, `0 bits` | `1 st / 0 bits` / `1 st / 0 bits` (state `1` E-unreachable) | same |
| `const0` vs `two_consts` varying `{0,1}`, `E_full` | **No** (`P` size `1` vs `2`) | `1 st / 0 bits` / `2 st / 1 bit` | `[1,1]` vs `[2,1]`, `0` vs `1 bit` | fixed `0 bits` vs varying `1 bit` | same |
| `const0` vs `delay2`, `E_full` | Yes T=1,2; **No** T=3+ | `1 st / 0 bits` / `3 st / 2 bits` | `0 bits` both at T=2 (`[1,1,1]`); delay2 still `0 bits` at T=3,4 | `1 st / 0 bits` / `3 st / 2 bits` | `0 bits` / `2 bits` |
| `not_a` vs `parity_accumulate`, `E_full` + fair iid law | pointwise **No**; output distributions exact equal lengths `1..4` (uniform, TV `0`) | `1 st / 0 bits` / `2 st / 1 bit` | — | `1 st / 0 bits` / `2 st / 1 bit` | `0 bits` / `1 bit` |

Notes on `parity_pair`: `C_arb` stationary is `1` bit because the parity
observation exposes two alternating residual classes; layered free-clock cost
is `0` bits because the external input `I={0}` is fixed and each layer has a
single reachable product state. The explicit singleton-context quotient
construction `replacement_from_singleton_state_quotient` produces a valid
2-state replacement for `R_parity4` with coupled counts `2 states / 1 bit`,
matching the product lower bound (checked in
`results.json::fixture_pairs.parity_pair.explicit_singleton_replacements`).

### 3.3 Hidden-initial fixture details

`min` over all `n <= 2` deterministic replacement tables under `E_multi_init`
(`bounded_stationary_replacement_search`):

| region | feasible 1-state tables (of 4) | feasible 2-state tables (of 256) | min reachable states / bits | feasible signature sha256 (prefix) |
|---|---:|---:|---|---|
| `R_const0_1state` | 1 | 56 | `1 / 0` | `60b89873...` |
| `R_delayed_switch` | 0 | 12 | `2 / 1` | `09c9438b...` |

Together with the explicit valid identity replacement for `R_delayed_switch`
(`2` replacement states, both reachable) and the absent valid 1-state
replacement, this certifies exact `C_arb` stationary `0` vs `1` bits for the
full declared `Q0`. Under `q0` only, both profiles are equal and the constant
one-state map is valid for both, so response equality on the incomplete
declaration does not prevent the cost separation.

### 3.4 Exhaustive two-state scan (collapse and quotient boundary)

`768` region declarations (`256` tables x `3` nonempty initial sets), each in
three singleton environments; profiles grouped exactly at stationary, `T=1`,
and `T=2`:

| environment | profile groups (stationary / T1 / T2) | collapse cost violations | quotient cost violations |
|---|---:|---:|---:|
| `E_empty_fixed0` | `1 / 1 / 1` | `0` | `384` |
| `E_fixed0_observe` | `10 / 3 / 8` | `0` | `128` |
| `E_full` | `244 / 10 / 136` | `0` | `0` |

The `E_full` scan is the interface-testing positive control: profiles are full
interface responses, grouping produces `244` stationary groups, and quotient
costs are constant within every group. The coarse contexts have many quotient
violations: e.g. under `E_empty_fixed0`, the first recorded witness is the
1-state constant-0 table with initial `{0}` versus the 2-state table with
initial `{1}` that outputs `0` on `a=0` but outputs `1` from state `1` on
`a=1`; both have constant external response `0` and `C_arb=0` bits, while
`C_quot` is `0` vs `1` bit. (Full tables are stored in
`results.json::exhaustive_scan.environments.E_empty_fixed0.quotient_violation_example`.)

## 4. Scope, related results, and what is not claimed

- **Deterministic finite-state only.** Theorems 1–7 use exact deterministic
  totality and finite response trees/canonical Mealy machines. No claim is
  made for stochastic kernels, weighted automata, approximate metrics, or
  statistical equivalence; a distributional weakening is explicitly refuted in
  Theorem 6.
- **Linear/tensor scope.** Round 3 proved for unrestricted linear replacement
  `min rank(S) = rank(W T|_U)`, a function of the restricted map
  `W T|_U`. The same feasible-set invariance gives collapse for any intrinsic
  restricted linear/tensor class across response-equal maps, while relative
  classes tied to `R`'s tensor factorization require separate analysis; lane 5
  owns the constrained local/CP/sparse rank counterexamples and exact scope.
- **Don't-care/closed cover.** Masked observations are modeled inside total
  deterministic `nu`; minimum closed cover/non-unique minimization and its
  complexity are lane 2 scope. The only claim here is that a declared partial
  observation class preserves intrinsic collapse, while quotient/full-cost
  mismatch can fail.
- **No new structural invariant.** Theorem 1 is feasible-set invariance plus
  classical Myhill–Nerode minimality. It implies the Round-4 target is closed
  negatively for exact response-matched scans: no exact response-equal pair
  can have different exact `C_arb` under the same declaration and intrinsic
  replacement class; any observed cost difference must come from a changed
  declaration, a relative replacement class, or a weaker response comparison
  (distributional, hidden initials, finite-horizon truncation, unobserved
  port). This is consistent with Round 3's scan (`0` equal-response cost
  pairs).
- **No operational claim.** No claim of a new operational advantage or novel
  resource theory; see Round 3 report §7/§9 for source-audit caveats.

## 5. Reproduction, artifacts, hashes, open risks

```bash
python3 -m experiments.context4_collapse.checker
python3 -m pytest -q tests/test_context4_collapse.py
```

Files:

The lane reuses `experiments/contextual_theory/model.py` (no duplicate model)
and adds:

- `fixtures.py`: all exact regions/environments above.
- `collapse.py`: canonical response-tree/rooted-machine keys, response
  profiles, singleton exact cost formulas, bounded exhaustive replacement-table
  search, serialization helpers.
- `checker.py`: deterministic `run_checks()`, fixture pair reports,
  distributional exact Fraction check, exhaustive two-state scan, writes
  `results.json`.
- `results.json`: exact machine-readable outputs (content digest recorded in
  `results_content_sha256`).
- `notes.md`, `claims.tsv` (canonical columns, `owner=lane-1-context4-collapse`,
  `round=4`).
- `tests/test_context4_collapse.py`: 10 exact tests covering theorems,
  fixtures, distributional Fractions, bounded search, exhaustive scan, and
  claims/result consistency.

**Open risks / questions.**

1. Exact arbitrary replacement synthesis for general `|Q|>1` has no closed
   formula here (`E_multi_init` is certified by exhaustive 1-state search plus
   a valid 2-state identity replacement and bounded `<=2` search; `E_phase_mask`
   by one-state validity because 0 bits is the global lower bound). This is the
   same Round-3 open synthesis gap, not hidden by the collapse theorem.
2. The interface-testing sufficient condition for quotient collapse borrows
   Round-3 Theorem 6; we did not classify all environments where `E`-response
   determines enough for `C_quot` equality, only the sufficient condition and
   concrete failure witnesses.
3. Constrained relative tensor/quotient classes are only classified at the
   intrinsic-vs-relative level; exact constrained rank/minrank scope is lane 5.
4. The exhaustive scan is limited to 2-state machines over `A=B={0,1}` in three
   singleton environments and horizons `<=2`; the theorem is general but the
   finite scan is not an asymptotic or multi-state completeness claim.
5. Distributional fixture is deterministic with rational arithmetic for
   lengths `1..4`; the uniform-output argument for all lengths is the exact
   triangular-bijection proof, not a stochastic-state implementation.
6. Encoder/initial-map table accounting is deliberately excluded from the
   state-count/persistent-bit unit; if future work charges those tables, use
   indexed profile equality and recompute totals.
