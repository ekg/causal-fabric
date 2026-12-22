# Round-9 lane `renorm-compose`: quotient uniqueness, composition algebra, cost accounting

Status labels used below: **proved** (structural proof plus exact finite checks), **refuted** (explicit exact finite counterexample), **numerically supported** (finite scan supporting only; no asymptotic claim). Exact arithmetic only: finite Boolean states over GF(2), exact integer counts, deterministic software. No numerical SVD or floating tolerance enters this lane.

## 0. Declared model and timing conventions

ECA rule convention: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.

A width-`w` open block transducer has hidden state `x ∈ {0,1}^w` (bit `i` is cell `i`, state integer `Σ x_i 2^i`), external boundary input stream `u_t = (u_L,t, u_R,t)` with `x_{-1}=u_L`, `x_w=u_R`, all `2^w` rows initial, and output readout `out(x) = (x_0, x_{w-1})` (for `w=1` both ports read `x_0`). Two output timing conventions are declared separately:

- **Current-edge / pre-update** (`current`): `y_t = out(x_t)` and `x_{t+1} = step(x_t,u_t)`. Observations for `T` boundary-input steps `u_0,...,u_{T-1}` are `y_0,...,y_T`; this is a Mealy machine with `λ(q,u)=out(q)`.
- **Next-edge / post-update** (`next`): `x_{t+1}=step(x_t,u_t)` and `y_t=out(x_{t+1})`; this is a Mealy machine with `λ(q,u)=out(δ(q,u))`.

A generic deterministic Mealy machine is `(Q,Σ,Γ,δ,λ,Q_init)` with timing `out_t = λ(q_t,in_t)`, `q_{t+1} = δ(q_t,in_t)`. All machines checked here are complete, deterministic, finite, and time-invariant (`clock_bits=0` unless a phase clock is explicitly supplied and charged separately).

## 1. Uniqueness of the minimal deterministic realization (proved)

For a declared external interface (input alphabet `Σ`, output alphabet `Γ`, timing convention, and initial-state set `Q_init`), define the residual behavior of a state `q` as the map `B_q: Σ* → Γ*`, `B_q(w) =` output sequence on input word `w`. Say `q ~ q'` iff `B_q = B_q'`.

**Theorem 1 (Myhill–Nerode uniqueness).** Let `R` be the states reachable from `Q_init`. The quotient `M/~` on `R` is a deterministic Mealy realization of the same external behavior, has pairwise distinct residual behaviors on all its states, and any deterministic Mealy realization `N` of the same behavior (with the same declared interface) has `|N| ≥ |M/~|` states. Hence the minimal realization is unique up to an isomorphism preserving outputs, transitions, inputs, and initial set.

**Proof.** Every reachable state of any realization `N` corresponds to the residual behavior of the input word reaching it (for multi-initial `Q_init`, the set of residuals generated from `Q_init`). States of `N` receiving the same residual behavior may be merged, and states receiving distinct residuals cannot be merged without changing behavior. The quotient `M/~` has exactly one state per distinct reachable residual, so the map from states of `M/~` to states of `N` sending each residual to the state realizing it is injective and compatible with `δ,λ` and initial states; therefore `|N| ≥ |M/~|` and equality forces a bijection, hence isomorphism.

Mechanical validation (`data/results.json`, `checks.tiny_mealy_uniqueness`):
- Exhaustive enumeration of **260** complete deterministic Mealy machines with 1–2 states, binary input/output alphabets, `q0=0`: **148** distinct canonical minimal codes; all **33,670** pairs checked exactly by product BFS: canonical minimal code equal iff behavior equal, **0 mismatches**; idempotence **0 failures**; quotient pairwise distinguishability **0 failures**; replay on all words length ≤4 gave **8,060** checks, **0 failures**.
- Deterministic stride sample of **484** machines from the exhaustive **46,916** 1–3-state enumeration: **2,904** state-relabeling checks, **0 failures**; **7,260** replay checks, **0 failures**.
- CA multi-initial (all rows initial) cases Rule 90/width 2 (`T=0,1` and full), Rule 170/width 3 (`T=1`): quotient replay, pairwise distinguishability (shortest distinguishing words found), idempotence, and state-relabeling invariance **0 failures** (`checks.ca_block_uniqueness`).

**Bounded-horizon interface.** For horizon `T` observations `y_0..y_T` under the current-edge convention, equivalence of states is partition refinement for Mealy input words of length `≤ T+1`; the resulting quotient exists and is unique by the same residual argument restricted to words of length `≤ T+1`. Cross-check against the independent Round-9 baseline `experiments/round9_coord_horizon`: for all 16 affine rules, widths 1–4, horizons `T=0..2` (320 cases), `|Q_T| = 2^{formula_rank(a,b,c,w,T)}`, **0 mismatches** (test `test_bounded_quotient_matches_coord_horizon_formula`).

### Timing convention matters (proved / exact witness)

For Rule 170 (`f(l,c,h)=h`) at width 1 with current-edge readout, state `x_0` is read out at `t=0`, so the two states are distinguishable (minimal state count 2). With next-edge readout, `x_1 = u_R` is independent of `x_0`, so all states are behaviorally equivalent (minimal state count 1). Exact scan over all 256 rules at width 1 (`checks.timing_conventions`): current-edge `{2: 256}`; next-edge `{1: 16, 2: 240}`; the 16 rules with constant update in the center coordinate differ. Therefore a timing convention is part of the declared interface and cannot be omitted.

## 2. Spatial composition, temporal cascade, feedback, and replacement invariance

### Spatial composition (proved)

For two open current-edge blocks `A` (left, width `w_A`) and `B` (right, width `w_B`), gluing identifies the shared cut instantaneously: `u^A_R,t = y^B_L,t = x^B_{t,0}` and `u^B_L,t = y^A_R,t = x^A_{t,w_A-1}`; external ports are `(u^A_L, u^B_R)` and external outputs `(y^A_L, y^B_R)`. The composite state is `(x^A,x^B)` with component updates using the current neighbour edge. Under the current-edge convention, this is exact:

**Theorem 2.** `A || B` is isomorphic to the width-`w_A+w_B` open block with the same local rule under the stated encoding and output convention. It preserves all finite external input/output traces from all initial rows. Replacing either component by a behaviorally equivalent realization (including its minimal quotient) preserves the external behavior of the composite.

**Proof.** The state bijection `(x^A,x^B) ↦ concat(x^A,x^B)` commutes with every local update and readout: interior edge cells of the concatenated row are exactly the boundary inputs supplied by the other block. Replacement invariance is congruence: equivalent components produce identical output streams for every external input history; internal interface streams are determined inductively from t=0, so composite outputs coincide for every finite word.

Exact checks (`checks.width1_plus1_vs_width2`, all 256 rules, width 1+1 vs width 2): **5,120** structural transition/output comparisons, **21,504** bounded trace replay checks, and **1,024** quotient-count comparisons (`T=0,1,2` and full): **0 failures**, always `q(1||1)=q(2)=4`, state bits `1+1=2`; no strict compression at width 1+1. This is an exact equality witness, not a generic equality: larger widths do compress (Section 3).

### Temporal cascade (proved with declared state handoff; naive trace-only replacement refuted)

A `T`-step time slab exposes (trace `y_0..y_T`, final physical state `q_T`) for input boundary words of length `T`. Cascading slab 1 (`T1`) into slab 2 (`T2`) identifies the final state of slab 1 with the initial state of slab 2 and drops the duplicated boundary observation `y_{T1}`; the result is exactly the `T1+T2` direct behavior. Exact replay over 5 declared cases (`checks.temporal_cascade.cases`) gave **960** direct cascade checks and **960** handoff-quotient replacement checks, **0 failures**.

The handoff quotient `C_T` is defined by `C_0(q)=` identity of `q` and `C_{t+1}(q) = (out(q), (C_t(δ(q,u)))_{u∈U})`, with equality of canonical signatures as classes. By induction, `C_T(p)=C_T(q)` iff for every input word of length `T` both the trace and the final physical state coincide. In contrast, the trace-only horizon quotient removes states that agree on `y_0..y_T` but differ in final state; it is not a valid handoff interface for a following slab.

**Exact counterexample to naive trace-only slab replacement (refuted).** Rule 170, width 4, `T1=1`, `T2=1`: the trace-only slab-1 quotient has **8** classes, while the handoff quotient has **16**. States `0` (`0000`) and `4` (`x_2=1`) lie in the same trace-only class (all `u_0∈{0,1}` traces equal `(0,0),(0,0)`), but their slab-1 final states are `0` and `2`, and on word `u_0=(0,0), u_1=(0,0)` their length-3 traces are `(0,0),(0,0),(0,0)` versus `(0,0),(0,0),(1,0)`. Thus no cascade using only slab-1 trace equivalence can reproduce both behaviors. Two further exact counterexamples found in the declared search (`checks.temporal_cascade.trace_only_counterexamples`): Rule 102 width 4 (`trace classes 8`, `handoff 16`, pair `0,4`) and Rule 90 width 6 (`trace classes 16`, `handoff 64`, pair `0,4`).

### Feedback / ring closure (proved)

Closing both external ports (`u_L=y_R`, `u_R=y_L`) yields the ring update with wrap-around neighbours, exactly matching direct ring simulation. Exact checks over all 256 rules, widths 1–3, steps `0..2`: **10,752** trace checks, **0 failures**. Closed-loop quotient state count is at most open-loop quotient state count because open-loop behavioral equivalence refines closed-loop equivalence; exact scan over all 256 rules, widths 1–4 (**1,024** cases) gives **258** strict closed-loop compressions and **766** equality/no-gain cases, **0 violations** (`checks.feedback.closed_loop_compression_scan`), e.g. Rule 1 width 3: open quotient 7, closed quotient 5. Replacement replay for four selected cases: **96** checks, **0 failures**.

## 3. Submultiplicativity and exact compression witnesses (proved)

**Theorem 3 (submultiplicativity).** For any declared synchronous spatial composition interface, let `q(A)`, `q(B)`, `q(A||B)` be minimal quotient state counts. Then
`q(A||B) ≤ q(A) q(B)` and `state_bits(A||B) = ceil(log2 q(A||B)) ≤ state_bits(A)+state_bits(B)`.

**Proof.** Let `[q_A]`, `[q_B]` be component quotient classes. By congruence (Theorem 2), component-equivalent pairs `(q_A,q_B)` induce equivalent composite external behavior. Therefore the map `([q_A],[q_B]) ↦ [composite behavior]` from the reachable product of quotient classes onto composite quotient classes is well-defined and surjective, so the number of composite classes is at most the product count. Bit subadditivity follows from monotonicity of `ceil(log2 ·)` and `ceil(x+y) ≤ ceil(x)+ceil(y)`.

Exact finite witnesses (`checks.spatial_compression_scan`, `checks.spatial_replacement`):
- **Strict compression under bounded current-edge interface:** scan of all 256 rules, widths 4+4 vs width 8, `T=0,1`: **512** checks, **512** strict compressions, **0** equality cases, **0** subadditivity violations. Examples: Rule 90 `T=1`: `q(4)=16`, `q(A||B)=q(8)=16 < 256`, state bits `4 < 8`; Rule 170 `T=1`: `q(4)=8`, `q(8)=8 < 64`, bits `3 < 6`; Rule 110 `T=1`: `q(4)=12`, `q(8)=12 < 144`.
- **Equality witness:** width 1+1 vs width 2 exactly equal for all 256 rules (1024/1024 cases); Rule 90 width 4+4 full minimization is also equality (`q(4)=16`, `q(8)=256=16²`).
- **Nonlinear full-behavior strict witness:** Rule 110 width 8 full quotient has **234** states (`< 256`, `< 16²` with `q(4)=16`). Exact product BFS proves states `22` and `26` (rows `01101000` and `01011000` in cell order) have `distinguishing_word = None` and lie in the same quotient class. This is an exact finite computation, not an asymptotic claim.
- **Full scan** all 256 rules, widths 4+4 vs 8: **228** strict cases, **28** equality cases, **0** violations. (Supporting finite scan; no universal claim for all widths/rules beyond the structural theorem.)
- **Minimized-vs-unminimized composite replay:** Rule 90 width 4: `T=0` component quotient 4 (from 16 states), unminimized composite 256 states, component-minimized composite 16 states, global quotient 4 states, **512** replay checks; `T=1` component quotient 16, unminimized composite 256, global quotient 16, **2,560** checks; Rule 0 width 2+2 full, global quotient 4 from 256 composite states, **160** checks; Rule 110 width 4+4 full, global quotient 234, **2,560** checks. All **0 failures**.

## 4. Cost accounting under composition (separate fields; declared encoding)

Cost is never collapsed into one scalar. The declared dense-table encoding charges:
`state_bits = ceil(log2 q)`; `transition_entries = q·|Σ|`; `output_entries = q`;
`transition_table_bits = transition_entries·ceil(log2 q)`;
`output_table_bits = output_entries·ceil(log2 |Γ_distinct|)`;
`program_bits_declared_dense_table = transition_table_bits + output_table_bits`;
`encoder_table_bits = physical_state_space·ceil(log2 q)` when `q < physical_state_space` (0 when identity encoding), else 0;
`external_interface_bits_per_step = input_port_bits + output_port_bits`;
`clock_bits = 0` for time-invariant machines; `supplied_clock_bits` charged separately when a phase controller is explicitly supplied; a uniform rule program (`8 + ceil(log2 width)` bits) is reported separately from dense tables.

Exact examples (`checks.cost_accounting` and tests):
- **Spatial composition, Rule 90, widths 4+4, `T=1`:** components have `q=16`, bits `4+4`; global quotient `q=16`, bits `4` (saved 4); external interface stays **4** bits/step (2 in + 2 out), internal glue adds **2** bits/step, component port sum is **8** bits/step; `clock_bits=0`; composite transition table `16·4·4=256` bits, output table `32` bits, declared program `288` bits; because physical rows are `2^8=256` and quotient `q=16`, declared encoder table adds `256·4=1024` bits. Thus state bits decrease while declared fixed encoder storage increases; no claim of total scalar reduction is made.
- **Temporal slab, Rule 170 width 4 `T1=1,T2=1`:** trace-only slab quotient `q=8` (3 bits, encoder 48, program 112) is insufficient for handoff; handoff quotient `q=16` (4 bits, program 288) or exposing the 4-bit physical final row is required. Time-invariant `clock_bits=0`; an explicit horizon phase controller is charged `ceil(log2(T+1))=1` bit separately.
- **Closed ring:** external interface drops from 4 bits/step (open) to 2 output bits/step, while the 2-bit internal feedback wiring is charged separately; clock bits remain 0.

### Exact refutations of naive composition-cost claims (`checks.cost_accounting.naive_claims`)

1. `q(A||B) = q(A)q(B)` — **refuted** by Rule 90 4+4 `T=1`: `16 < 256`.
2. `state_bits(A||B) = state_bits(A)+state_bits(B)` — **refuted** by same witness: `4 < 8`.
3. “Minimize each time slab on its trace interface and cascade” — **refuted** by Rule 170 width 4 `T1=T2=1` pair `0,4` (also Rule 102 width 4 and Rule 90 width 6).
4. “Pre-update and post-update output conventions give the same minimal state count” — **refuted** by Rule 170 width 1: `2` vs `1` (and 16 rules at width 1 differ).
5. “External interface bits per step double under spatial composition” — **refuted**: external interface stays 4; internal glue adds 2; component port sum is 8.
6. “Minimizing a composite always reduces declared persistent+encoder storage” — **refuted under the declared dense-table encoding** by Rule 90 width 8 `T=1`: state bits `8→4` but encoder table adds `1024` bits.
7. “Time-invariant composition requires clock bits” — **refuted**: `clock_bits=0` for all time-invariant composed machines checked.
8. “An explicit horizon clock is free” — **refuted under separate accounting**: `ceil(log2(T+1))` bits charged separately (`T=1` gives 1 bit).

## Scope, limitations, and objections

- The uniqueness theorem is for complete deterministic time-invariant Mealy machines with declared alphabets, timing convention, and initial-state set; nondeterministic, stochastic, partial, or timed interfaces are outside this lane.
- CA checks use all initial rows, open boundary inputs, current-edge readout unless stated; fixed background/reachable-subset initializations, other boundary models, post-update composition wiring with delay, and nonlinear asymptotic scaling are separate.
- Bounded scans (all 256 rules at declared widths/horizons) are exact finite enumerations supporting the structural theorems; they do not establish asymptotic claims over width or horizon. Rule 110 width-8 quotient 234 is a finite exact certificate only.
- Cost accounting is encoding-dependent. The dense-table encoder result shows a concrete tradeoff; alternative encodings (e.g. explicit linear maps for affine quotients, compressed uniform rule programs, symbolic transition descriptions, hardware clocks) must be charged under their own declared models and are not conflated with the dense-table numbers. The `rule_program_bits_uniform` field is reported separately and is not claimed to be generic complexity.
- Independent adversarial replication and primary-source novelty audit are not performed in this lane; status labels here are local proofs and exact finite checks. Manifest hashes tie `data/results.json` to committed source/test/notes/claims files.
